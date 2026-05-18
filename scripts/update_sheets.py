import csv
from datetime import date
from typing import Any

import gspread
from google.oauth2.service_account import Credentials

from scripts.config import DATA_DIR, get_env, parse_service_account_json

SHEET_HEADERS = ["date", "company", "role", "location", "score", "skills", "summary", "url", "status"]


def export_rows_to_csv(rows: list[list[Any]]) -> str:
    output_path = DATA_DIR / "jobs_for_sheets.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(SHEET_HEADERS)
        writer.writerows(rows)

    return f"Google Sheets not configured. Exported rows locally to {output_path}."


def build_sheet_rows(jobs: list[dict[str, Any]]) -> list[list[Any]]:
    today = date.today().isoformat()
    rows = []

    for job in sorted(jobs, key=lambda item: item.get("score", 0), reverse=True):
        rows.append(
            [
                today,
                job.get("company", ""),
                job.get("role", ""),
                job.get("location", ""),
                job.get("score", 0),
                ", ".join(job.get("key_skills", [])),
                job.get("fit_summary", ""),
                job.get("url", ""),
                "new",
            ]
        )

    return rows


def get_gspread_client() -> gspread.Client:
    service_account_value = get_env("GOOGLE_SERVICE_ACCOUNT_JSON")
    credentials_info = parse_service_account_json(service_account_value)

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    credentials = Credentials.from_service_account_info(credentials_info, scopes=scopes)
    return gspread.authorize(credentials)


def ensure_headers(worksheet: gspread.Worksheet) -> None:
    existing_headers = worksheet.row_values(1)
    if existing_headers != SHEET_HEADERS:
        worksheet.update("A1:I1", [SHEET_HEADERS])


def update_google_sheet(jobs: list[dict[str, Any]]) -> str:
    rows = build_sheet_rows(jobs)

    sheet_id = get_env("GOOGLE_SHEETS_ID")
    service_account_value = get_env("GOOGLE_SERVICE_ACCOUNT_JSON")
    if not sheet_id or not service_account_value:
        return export_rows_to_csv(rows)

    try:
        client = get_gspread_client()
        spreadsheet = client.open_by_key(sheet_id)
        worksheet = spreadsheet.sheet1
        ensure_headers(worksheet)

        existing_urls = set(worksheet.col_values(8)[1:])
        new_rows = [row for row in rows if row[7] not in existing_urls]

        if new_rows:
            worksheet.append_rows(new_rows, value_input_option="USER_ENTERED")
            return f"Added {len(new_rows)} new row(s) to Google Sheets."

        return "No new rows were added because all job URLs already exist in Google Sheets."
    except Exception as exc:
        fallback_message = export_rows_to_csv(rows)
        return f"Google Sheets update failed: {exc}. {fallback_message}"


if __name__ == "__main__":
    from scripts.analyze_jobs import analyze_jobs
    from scripts.scrape_jobs import scrape_jobs

    update_google_sheet(analyze_jobs(scrape_jobs()))
