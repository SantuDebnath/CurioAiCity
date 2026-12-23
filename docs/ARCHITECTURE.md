# Architecture

## Current structure

- `curioai/news.py`: fetches source articles
- `curioai/models.py`: defines the Article domain model
- `curioai/database.py`: persists articles in SQLite
- `curioai/briefing.py`: creates an AI-generated daily briefing
- `curioai/emailer.py`: delivers briefings by email
- `curioai/learning.py`: concept and story explanations, headline retrieval, mentor
  replies, and Gemini text/image/PDF prompts
- `curioai/knowledge.py`: Gemini embeddings and local SQLite vector-index storage
- `curioai/research.py`: LangChain prompts and conditional LangGraph research workflow
- `curioai/mcp_server.py`: read-only stdio MCP server for local archive tools
- `curioai/mcp_client.py`: MCP stdio client used by the LangGraph retrieval node
- `curioai/cli.py`: orchestrates the phase 0 workflow
- `app.py`: Streamlit UI for AI Daily, Academy, Mentor, Discover, Radar, My Curio,
  Briefings, Playground, and the product roadmap

## Data flow

Hacker News API -> Article model -> SQLite -> Dashboard

Hacker News API -> Article model -> Gemini -> Markdown briefing -> optional email

Saved headline metadata -> Gemini embeddings -> SQLite cosine search
  -> MCP vector-search tool -> LangGraph Discovery -> Analysis
  -> Verification -> Learning -> cited answer

Local learner preferences + prompt -> Gemini Mentor (current browser session)

Learner preferences, saved stories, and completed topics -> local SQLite only

Learner interests + title keywords -> local content recommendations

Uploaded images/PDFs -> Gemini inline request -> response (not persisted by the app)

## Current boundaries

- Research embeds and retrieves headline metadata, not article bodies.
- The vector index is a local SQLite prototype that stores JSON embeddings and
  linearly scans them; it is not a dedicated, scale-optimized vector database.
- LangGraph runs sequential specialist nodes with one shared Gemini model. The
  Verification node checks against headlines and does not independently verify facts.
- The MCP server is read-only and uses stdio. The research workflow starts a local MCP
  subprocess to retrieve vector matches; other MCP clients can connect to the server
  independently.
- AI Discover and AI Radar use transparent keyword heuristics, not verified trend analysis.
- My Curio recommendations are title-keyword matches, not learned personalization.
- The mentor uses a single Gemini call and a short browser-session conversation, not an
  autonomous agent or a multi-agent orchestrator.
- Email is user-triggered and the briefing window can be daily or weekly. No scheduler
  or audio generation is connected.
- The local profile is for a single local user and is not authentication or cloud sync.
