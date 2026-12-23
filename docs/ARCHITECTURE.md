# Architecture

## Current structure

- `curioai/news.py`: fetches source articles
- `curioai/models.py`: defines the Article domain model
- `curioai/database.py`: persists articles in SQLite
- `curioai/briefing.py`: creates an AI-generated daily briefing
- `curioai/emailer.py`: delivers briefings by email
- `curioai/cli.py`: orchestrates the phase 0 workflow
- `app.py`: presents stored stories in Streamlit

## Data flow

Hacker News API -> Article model -> SQLite -> Dashboard

Hacker News API -> Article model -> Gemini -> Markdown briefing -> optional email
