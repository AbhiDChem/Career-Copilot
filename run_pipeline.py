from scripts.analyze_jobs import analyze_jobs
from scripts.scrape_jobs import scrape_jobs
from scripts.send_digest import send_digest
from scripts.update_sheets import update_google_sheet


def main() -> None:
    print("Starting AI ChemE Research Career Copilot pipeline...")

    jobs = scrape_jobs()
    print(f"Scraped {len(jobs)} job(s).")

    analyzed_jobs = analyze_jobs(jobs)
    print(f"Analyzed {len(analyzed_jobs)} job(s).")

    sheet_result = update_google_sheet(analyzed_jobs)
    print(sheet_result)

    digest_result = send_digest(analyzed_jobs)
    print(digest_result)

    print("Pipeline completed.")


if __name__ == "__main__":
    main()
