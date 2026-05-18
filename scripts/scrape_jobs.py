import re
from typing import Any
from urllib.parse import urlparse

import requests

from scripts.config import DATA_DIR, TARGET_COMPANIES, TARGET_KEYWORDS, get_env, load_json_file, write_json_file

FIRECRAWL_URL = "https://api.firecrawl.dev/v2/scrape"

SOURCE_PAGES = [
    {
        "name": "Indeed Singapore Search",
        "company_hint": "",
        "url": "https://sg.indeed.com/jobs?q=chemical+engineering+research+sustainability+semiconductor&l=Singapore",
    },
    {
        "name": "MyCareersFuture Search",
        "company_hint": "",
        "url": "https://www.mycareersfuture.gov.sg/search?search=chemical%20engineering%20research&sortBy=new_posting_date&page=0",
    },
    {
        "name": "Micron Careers",
        "company_hint": "Micron",
        "url": "https://careers.micron.com/careers",
    },
    {
        "name": "Shell Careers",
        "company_hint": "Shell",
        "url": "https://www.shell.com/careers.html",
    },
    {
        "name": "Neste Careers",
        "company_hint": "Neste",
        "url": "https://www.neste.com/careers",
    },
    {
        "name": "A*STAR Careers",
        "company_hint": "A*STAR",
        "url": "https://careers.astar.edu.sg/",
    },
    {
        "name": "GlobalFoundries Careers",
        "company_hint": "GlobalFoundries",
        "url": "https://gf.com/careers/job-search/",
    },
    {
        "name": "ExxonMobil Careers",
        "company_hint": "ExxonMobil",
        "url": "https://jobs.exxonmobil.com/",
    },
    {
        "name": "Applied Materials Careers",
        "company_hint": "Applied Materials",
        "url": "https://careers.appliedmaterials.com/careers",
    },
    {
        "name": "GSK Careers",
        "company_hint": "GSK",
        "url": "https://jobs.gsk.com/",
    },
    {
        "name": "Lonza Careers",
        "company_hint": "Lonza",
        "url": "https://www.lonza.com/careers",
    },
]

JOB_LINK_HINTS = [
    "/job",
    "/jobs",
    "/careers",
    "/career",
    "jobid",
    "job-id",
    "vacancy",
    "position",
    "opening",
    "opportunit",
    "apply",
]

EXCLUDED_LINK_HINTS = [
    "linkedin.com",
    "facebook.com",
    "instagram.com",
    "twitter.com",
    "youtube.com",
    "privacy",
    "cookie",
    "terms",
    "help",
    "login",
    "signup",
]


def firecrawl_scrape(url: str, api_key: str) -> dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "url": url,
        "formats": ["markdown", "links"],
        "onlyMainContent": True,
        "timeout": 60000,
        "blockAds": True,
    }

    response = requests.post(FIRECRAWL_URL, headers=headers, json=payload, timeout=90)
    response.raise_for_status()
    result = response.json()

    if not result.get("success", True):
        raise RuntimeError(f"Firecrawl scrape failed for {url}: {result}")

    return result.get("data", result)


def normalize_url(url: str) -> str:
    return url.strip().rstrip("/")


def extract_markdown_links(markdown: str) -> list[str]:
    pattern = r"\[[^\]]+\]\((https?://[^)]+)\)"
    return re.findall(pattern, markdown or "")


def looks_like_job_link(url: str) -> bool:
    lower_url = url.lower()
    if any(hint in lower_url for hint in EXCLUDED_LINK_HINTS):
        return False
    return any(hint in lower_url for hint in JOB_LINK_HINTS)


def extract_candidate_links(scrape_data: dict[str, Any]) -> list[str]:
    links = scrape_data.get("links") or []
    markdown = scrape_data.get("markdown", "")
    links.extend(extract_markdown_links(markdown))

    clean_links = []
    seen = set()
    for url in links:
        if not isinstance(url, str):
            continue
        if not url.startswith("http"):
            continue
        normalized = normalize_url(url)
        if normalized in seen:
            continue
        if not looks_like_job_link(normalized):
            continue
        clean_links.append(normalized)
        seen.add(normalized)
    return clean_links


def find_location(text: str) -> str:
    location_patterns = [
        r"Singapore",
        r"Jurong",
        r"Tuas",
        r"Woodlands",
        r"one-north",
    ]
    for pattern in location_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(0)
    return "Singapore"


def find_company(text: str, company_hint: str, url: str) -> str:
    if company_hint:
        return company_hint

    for company in TARGET_COMPANIES:
        if company.lower().replace("*", "") in text.lower().replace("*", ""):
            return company

    domain = urlparse(url).netloc.replace("www.", "")
    return domain.split(".")[0].title()


def clean_title(title: str) -> str:
    title = title.strip()
    separators = ["|", "-", "–"]
    for separator in separators:
        if separator in title:
            parts = [part.strip() for part in title.split(separator) if part.strip()]
            if parts:
                return parts[0]
    return title


def is_relevant_job(title: str, content: str) -> bool:
    combined_text = f"{title} {content}".lower()
    score = sum(1 for keyword in TARGET_KEYWORDS if keyword in combined_text)
    return score >= 2


def build_job_record(job_url: str, api_key: str, source: dict[str, str]) -> dict[str, Any] | None:
    try:
        scrape_data = firecrawl_scrape(job_url, api_key)
    except Exception as exc:
        print(f"Skipping job page because scraping failed: {job_url} ({exc})")
        return None

    metadata = scrape_data.get("metadata", {})
    markdown = scrape_data.get("markdown", "")
    title = clean_title(metadata.get("title", "Untitled role"))

    if not is_relevant_job(title, markdown):
        return None

    text_for_detection = f"{title}\n{markdown}"
    company = find_company(text_for_detection, source["company_hint"], job_url)
    location = find_location(text_for_detection)

    return {
        "source": source["name"],
        "company": company,
        "role": title,
        "location": location,
        "url": job_url,
        "description": markdown[:12000],
    }


def scrape_jobs(max_jobs: int = 12) -> list[dict[str, Any]]:
    api_key = get_env("FIRECRAWL_API_KEY")
    sample_path = DATA_DIR / "sample_jobs.json"

    if not api_key:
        print("FIRECRAWL_API_KEY not found. Using sample data instead.")
        sample_jobs = load_json_file(sample_path)
        write_json_file(DATA_DIR / "raw_jobs.json", sample_jobs)
        return sample_jobs

    jobs = []
    seen_urls = set()

    for source in SOURCE_PAGES:
        if len(jobs) >= max_jobs:
            break

        print(f"Scraping source page: {source['name']}")
        try:
            source_data = firecrawl_scrape(source["url"], api_key)
        except Exception as exc:
            print(f"Skipping source because scraping failed: {source['url']} ({exc})")
            continue

        candidate_links = extract_candidate_links(source_data)
        for link in candidate_links[:5]:
            if len(jobs) >= max_jobs:
                break
            if link in seen_urls:
                continue

            job = build_job_record(link, api_key, source)
            if not job:
                continue

            jobs.append(job)
            seen_urls.add(link)

    if not jobs:
        print("No live jobs were collected. Falling back to sample data.")
        jobs = load_json_file(sample_path)

    write_json_file(DATA_DIR / "raw_jobs.json", jobs)
    return jobs


if __name__ == "__main__":
    scrape_jobs()
