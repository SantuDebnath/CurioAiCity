# CurioAI City

CurioAI City is a roadmap-driven AI discovery and learning platform: **Discover AI.
Understand it. Experiment with it.** This portfolio prototype is growing from the
existing Hacker News AI news agent.

## What works today

- **AI Daily:** refresh and search Hacker News AI headlines.
- **Story-to-learning:** request a level-adjusted explanation from a headline, with
  the headline-only evidence limitation made explicit.
- **AI Academy:** ask Gemini for explanations at beginner, intermediate, or advanced level; track completed topics locally.
- **AI Mentor:** get responses tailored to your locally saved skill level, goal, and interests.
- **AI Discover / Radar:** browse keyword categories and headline-mention trends.
- **AI Playground:** sync headline metadata into a persistent SQLite vector index,
  then run a retrieval-augmented research workflow, prompt experiments, and image/PDF
  prompts.
- **My Curio:** get headline-based recommendations and save stories, preferences, and
  learning progress in SQLite.
- **AI Briefings:** generate a daily or weekly focus-aware briefing and manually email
  it when SMTP settings are configured.
- **LangGraph research workflow:** Discovery, Analysis, Verification, and Learning
  specialist nodes run conditionally, with citations linked to retrieved headlines.
- **MCP:** the workflow retrieves through the local read-only MCP server, which also
  exposes headline search and latest-headline tools to MCP-compatible clients.

This is a sequential multi-role workflow prototype, not a team of independent,
autonomous agents: all model steps use the same Gemini model. Verification compares
model claims to retrieved headline metadata; it is not independent fact-checking.

## Run locally

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
python -m curioai.cli
streamlit run app.py
```

Add `GEMINI_API_KEY` to `.env` to enable Gemini features. In AI Playground, sync saved
headlines to create embeddings, then ask a question in the RAG demo. Embedding and
research requests use Gemini. Set `EMAIL_SENDER`, `EMAIL_PASSWORD`, and
`EMAIL_RECEIVER` for manual briefing delivery. News refresh is manual.

The vector index stores headline metadata only, not full article text. It uses
SQLite-backed JSON embeddings and cosine similarity for this local prototype; it is
not optimized for scale. Set `CURIOAI_VECTOR_DB` to override its default location.
The MCP server can also be started independently with `python -m curioai.mcp_server`
from the project directory; it uses stdio transport and exposes read-only local
archive tools. Image/PDF uploads are sent to Gemini for that request and are not
saved to the local archive.

Profiles and saved progress are local to this computer, with no login or cloud sync.
Automatic daily/weekly email scheduling, audio/video, independent agent teams,
accounts, analytics, and subscription features remain roadmap work.

## Test

```powershell
pytest
```

The original `ai-news-agent` repository remains unchanged.

