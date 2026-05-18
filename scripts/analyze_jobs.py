import json
from string import Template
from typing import Any

import requests

from scripts.config import CANDIDATE_PROFILE, DATA_DIR, PROMPTS_DIR, TARGET_KEYWORDS, get_env, read_text_file, write_json_file

GEMINI_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"


def build_prompt(job: dict[str, Any]) -> str:
    template_text = read_text_file(PROMPTS_DIR / "job_analysis_prompt.md")
    template = Template(
        template_text.replace("{{candidate_profile}}", "$candidate_profile")
        .replace("{{company}}", "$company")
        .replace("{{role}}", "$role")
        .replace("{{location}}", "$location")
        .replace("{{url}}", "$url")
        .replace("{{job_text}}", "$job_text")
    )
    return template.substitute(
        candidate_profile=CANDIDATE_PROFILE,
        company=job.get("company", ""),
        role=job.get("role", ""),
        location=job.get("location", ""),
        url=job.get("url", ""),
        job_text=job.get("description", ""),
    )


def parse_gemini_text(response_json: dict[str, Any]) -> str:
    candidates = response_json.get("candidates", [])
    if not candidates:
        raise ValueError(f"Gemini returned no candidates: {response_json}")

    parts = candidates[0].get("content", {}).get("parts", [])
    text_chunks = [part.get("text", "") for part in parts if "text" in part]
    return "".join(text_chunks).strip()


def call_gemini(prompt: str, api_key: str) -> dict[str, Any]:
    url = GEMINI_URL_TEMPLATE.format(api_key=api_key)
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.2,
        },
    }
    response = requests.post(url, json=payload, timeout=90)
    response.raise_for_status()
    raw_text = parse_gemini_text(response.json())
    return json.loads(raw_text)


def heuristic_analysis(job: dict[str, Any]) -> dict[str, Any]:
    text = f"{job.get('role', '')} {job.get('description', '')}".lower()
    keyword_hits = [keyword for keyword in TARGET_KEYWORDS if keyword in text]
    score = min(100, 45 + len(keyword_hits) * 8)

    if "semiconductor" in text:
        score += 5
    if "sustainability" in text or "carbon" in text:
        score += 5

    score = min(score, 100)
    key_skills = sorted(set(keyword_hits[:5] or ["research", "process engineering", "materials"]))

    return {
        "score": score,
        "fit_summary": "This role appears broadly relevant based on the title and job description keywords.",
        "key_skills": key_skills,
        "cv_focus": [
            "Highlight research methods and technical problem solving",
            "Emphasize materials or process-related experience",
            "Show alignment with the target industry domain",
        ],
        "missing_requirements": [
            "Review the full job post manually for tool-specific gaps",
        ],
    }


def normalize_analysis(analysis: dict[str, Any]) -> dict[str, Any]:
    return {
        "score": int(analysis.get("score", 0)),
        "fit_summary": str(analysis.get("fit_summary", "")).strip(),
        "key_skills": list(analysis.get("key_skills", [])),
        "cv_focus": list(analysis.get("cv_focus", [])),
        "missing_requirements": list(analysis.get("missing_requirements", [])),
    }


def analyze_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    api_key = get_env("GEMINI_API_KEY")
    analyzed_jobs = []

    for job in jobs:
        print(f"Analyzing: {job.get('role', 'Untitled role')}")
        if api_key:
            try:
                analysis = call_gemini(build_prompt(job), api_key)
            except Exception as exc:
                print(f"Gemini failed for {job.get('url', '')}. Using heuristic analysis instead. ({exc})")
                analysis = heuristic_analysis(job)
        else:
            analysis = heuristic_analysis(job)

        normalized = normalize_analysis(analysis)
        enriched_job = {**job, **normalized}
        analyzed_jobs.append(enriched_job)

    write_json_file(DATA_DIR / "analyzed_jobs.json", analyzed_jobs)
    return analyzed_jobs


if __name__ == "__main__":
    from scripts.scrape_jobs import scrape_jobs

    analyze_jobs(scrape_jobs())
