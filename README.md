# Bulk Certificate Automation Platform — IEEE INGÉNIEUX 2026 (2nd Place)

An automated bulk certificate generation and email distribution platform built during the **IEEE INGÉNIEUX 2026 Hackathon** (Mahindra University), securing **2nd Place**.

It replaces manual spreadsheet formatting and certificate dispatch with a Streamlit web interface that cleans participant datasets, validates domain-by-achievement template counts, and triggers an n8n workflow via webhook for individualized generation and email delivery.

## Architecture & Workflow

1. **Data Ingestion & Sanitization:** Accepts `.csv` and `.xlsx` participant lists, drops empty rows, trims header whitespace, casts columns safely to `object` dtype to prevent numeric/date null-fill errors, and replaces missing entries with `N/A`.
2. **Matrix Validation:** Accepts the number of event domains (`x`) and achievement tiers (`y`), enforcing an exact `x * y` template image upload check before dispatch.
3. **Webhook Orchestration:** Packages the cleaned CSV and template assets into a `multipart/form-data` HTTP `POST` request to an n8n workflow webhook and renders the returned execution status or JSON payload directly in the UI.

## Tech Stack

- **Language:** Python
- **Frontend / App:** Streamlit
- **Data Processing:** Pandas
- **Workflow Integration:** Requests + n8n Webhooks

## Quick Start

```bash
pip install -r requirements.txt
streamlit run hello.py
```

1. Upload a participant `.csv` or `.xlsx` file.
2. Configure the number of domains and achievement tiers.
3. Upload the matching `.png`/`.jpg` certificate templates.
4. Enter an active n8n webhook URL and trigger the batch run.
