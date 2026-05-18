# AI ChemE Research Career Copilot

A lean MVP that helps a Chemical & Biomolecular Engineering researcher in Singapore discover relevant jobs, score them with AI, store them in Google Sheets, and send a daily digest.

## What this MVP does

Running one command:

```bash
python run_pipeline.py
```

will:

1. scrape job listings from selected sources
2. analyze each job with Gemini
3. update Google Sheets
4. send a digest email

The project is intentionally simple:

- plain Python scripts
- readable functions
- minimal dependencies
- beginner-friendly setup

## Project structure

```text
career-copilot/
│
├── README.md
├── requirements.txt
├── .env.example
├── run_pipeline.py
│
├── prompts/
│   ├── job_analysis_prompt.md
│   └── email_digest_prompt.md
│
├── scripts/
│   ├── __init__.py
│   ├── config.py
│   ├── scrape_jobs.py
│   ├── analyze_jobs.py
│   ├── update_sheets.py
│   └── send_digest.py
│
├── data/
│   └── sample_jobs.json
│
└── docs/
    └── setup_guide.md
```

## Quick start

1. Install Python 3.10+.
2. Create a virtual environment.
3. Install dependencies.
4. Copy `.env.example` to `.env`.
5. Fill in your API keys.
6. Run `python run_pipeline.py`.

Detailed setup is in [docs/setup_guide.md](/C:/Users/ASUS/Documents/Codex/2026-05-15/hi/career-copilot/docs/setup_guide.md).

## How the pipeline works

### 1. Scraping

`scripts/scrape_jobs.py` uses Firecrawl to:

- scrape selected search pages and company career pages
- collect candidate job links
- scrape individual job pages
- keep only roles that match the target industries

### 2. AI relevance analysis

`scripts/analyze_jobs.py` sends each job to Gemini and asks for:

- relevance score
- fit summary
- key skills
- CV focus areas
- missing requirements

Gemini is asked to return raw JSON only.

### 3. Google Sheets update

`scripts/update_sheets.py` writes rows into a Google Sheet with the columns:

- `date`
- `company`
- `role`
- `location`
- `score`
- `skills`
- `summary`
- `url`
- `status`

### 4. Email digest

`scripts/send_digest.py` builds a concise digest and sends it through Gmail SMTP.

## Beginner-friendly fallback behavior

This project includes safe fallbacks so you can test the flow before every service is configured:

- No Firecrawl key: loads `data/sample_jobs.json`
- No Gemini key: uses a simple heuristic scorer
- No Google Sheets config: exports a local CSV instead
- No Gmail config: saves a local digest preview instead

This makes it easier to learn the pipeline step by step.

## Output files created during runs

When you run the pipeline, these files may be created in `data/`:

- `raw_jobs.json`
- `analyzed_jobs.json`
- `jobs_for_sheets.csv`
- `digest_preview.txt`

## Notes on future expansion

Later, you could add:

- a Lovable dashboard
- a Flask backend
- application tracking UI

Those are intentionally not implemented in this MVP.
