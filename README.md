# CurioAI City

CurioAI City is a multimodal, multi-agent platform for discovering AI developments,
understanding them, experimenting with AI, and applying what you learn.

## Current milestone

**Phase 0: Foundation**

- Typed article data model
- Hacker News AI story ingestion
- Gemini-powered daily briefing generation
- SQLite persistence
- Optional email delivery
- Streamlit dashboard
- Automated tests and CI

## Run locally

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
python -m curioai.cli
streamlit run app.py
```

Set `GEMINI_API_KEY` in `.env` before generating AI briefings.

## Test

```powershell
pytest
```

The original `ai-news-agent` repository remains unchanged.

