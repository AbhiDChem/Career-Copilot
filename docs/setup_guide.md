# Setup Guide

This guide walks through the MVP setup from zero.

## 1. Install Python

Install Python 3.10 or newer.

To confirm Python is installed:

```bash
python --version
```

## 2. Open the project folder

Move into the project directory:

```bash
cd career-copilot
```

## 3. Create a virtual environment

On Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

## 5. Create your environment file

Copy `.env.example` to `.env`.

On Windows PowerShell:

```bash
Copy-Item .env.example .env
```

On macOS or Linux:

```bash
cp .env.example .env
```

Then open `.env` and fill in the values.

## 6. Set up Firecrawl

Add:

```env
FIRECRAWL_API_KEY=your_firecrawl_key
```

The scraper uses Firecrawl's `POST /v2/scrape` endpoint to fetch markdown and links from search pages and company career pages.

## 7. Set up Gemini

Add:

```env
GEMINI_API_KEY=your_gemini_key
```

The analyzer sends each scraped job to Gemini's `generateContent` endpoint and requests JSON output only.

## 8. Set up Google Sheets

Create a Google Sheet and copy its sheet ID from the URL.

Example:

```text
https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit#gid=0
```

Add:

```env
GOOGLE_SHEETS_ID=your_sheet_id
```

### Create a Google service account

1. Open Google Cloud Console.
2. Create a project or choose an existing project.
3. Enable the Google Sheets API and Google Drive API.
4. Create a service account.
5. Create a JSON key.
6. Copy the full JSON content into `GOOGLE_SERVICE_ACCOUNT_JSON`.

You can either:

- paste the JSON directly into `.env` as one line
- store it in a local file and put the file path in `GOOGLE_SERVICE_ACCOUNT_JSON`

### Share the sheet

Share the Google Sheet with the service account email address from the JSON file.

If you skip this step, the script will not be able to write to the sheet.

## 9. Set up Gmail digest sending

Add:

```env
GMAIL_SENDER_EMAIL=your_gmail_address
DIGEST_RECIPIENT_EMAIL=where_you_want_the_digest_sent
GMAIL_APP_PASSWORD=your_gmail_app_password
```

### How to get a Gmail app password

1. Turn on 2-Step Verification for your Google account.
2. Open Google's App Passwords page.
3. Create an app password.
4. Paste that password into `.env`.

Do not use your normal Gmail password here.

## 10. Run the pipeline

```bash
python run_pipeline.py
```

## 11. What happens during a run

The pipeline will:

1. collect job listings
2. score them
3. push them to Google Sheets
4. send an email digest

## 12. Fallback behavior for learning and testing

If some services are not configured yet, the project still tries to stay usable:

- no Firecrawl key: sample jobs are loaded
- no Gemini key: heuristic scoring is used
- no Sheets config: CSV export is created
- no Gmail config: digest preview text file is created

This helps you learn the system one layer at a time.

## 13. Example API request patterns

### Firecrawl example

The scraper sends a request similar to:

```json
{
  "url": "https://example.com/careers",
  "formats": ["markdown", "links"],
  "onlyMainContent": true,
  "timeout": 60000,
  "blockAds": true
}
```

### Gemini example

The analyzer sends a request similar to:

```json
{
  "contents": [
    {
      "parts": [
        {
          "text": "Prompt text goes here"
        }
      ]
    }
  ],
  "generationConfig": {
    "responseMimeType": "application/json",
    "temperature": 0.2
  }
}
```

## 14. Recommended first test

Start simple:

1. leave all API keys empty
2. run `python run_pipeline.py`
3. confirm sample data flows through
4. then enable Firecrawl
5. then enable Gemini
6. then enable Google Sheets
7. finally enable Gmail

That sequence makes debugging much easier.
