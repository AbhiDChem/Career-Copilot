import smtplib
from email.message import EmailMessage

from scripts.config import DATA_DIR, get_env


def build_digest_text(jobs: list[dict], top_n: int = 10) -> str:
    ranked_jobs = sorted(jobs, key=lambda item: item.get("score", 0), reverse=True)[:top_n]

    lines = [
        "Subject: AI ChemE Research Career Copilot - Daily Digest",
        "",
        "Top job matches for today:",
        "",
    ]

    for index, job in enumerate(ranked_jobs, start=1):
        lines.extend(
            [
                f"{index}. {job.get('role', 'Untitled role')} - {job.get('company', 'Unknown company')}",
                f"Score: {job.get('score', 0)}",
                f"Location: {job.get('location', 'Unknown')}",
                f"Summary: {job.get('fit_summary', '')}",
                f"Key skills: {', '.join(job.get('key_skills', []))}",
                f"Link: {job.get('url', '')}",
                "",
            ]
        )

    return "\n".join(lines)


def save_digest_preview(digest_text: str) -> str:
    output_path = DATA_DIR / "digest_preview.txt"
    output_path.write_text(digest_text, encoding="utf-8")
    return f"Gmail not configured. Saved digest preview locally to {output_path}."


def send_digest(jobs: list[dict]) -> str:
    digest_text = build_digest_text(jobs)

    sender_email = get_env("GMAIL_SENDER_EMAIL")
    recipient_email = get_env("DIGEST_RECIPIENT_EMAIL")
    app_password = get_env("GMAIL_APP_PASSWORD")

    if not sender_email or not recipient_email or not app_password:
        return save_digest_preview(digest_text)

    message = EmailMessage()
    message["Subject"] = "AI ChemE Research Career Copilot - Daily Digest"
    message["From"] = sender_email
    message["To"] = recipient_email
    message.set_content(digest_text.replace("Subject: AI ChemE Research Career Copilot - Daily Digest\n\n", "", 1))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(message)
        return f"Daily digest email sent to {recipient_email}."
    except Exception as exc:
        preview_message = save_digest_preview(digest_text)
        return f"Gmail send failed: {exc}. {preview_message}"


if __name__ == "__main__":
    from scripts.analyze_jobs import analyze_jobs
    from scripts.scrape_jobs import scrape_jobs

    send_digest(analyze_jobs(scrape_jobs()))
