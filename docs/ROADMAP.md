# Roadmap

## Current implementation status

- **Working:** Hacker News ingestion, SQLite persistence, headline search, and
  duplicate suppression.
- **Working with `GEMINI_API_KEY`:** daily briefing generation, level-adjusted
  concept explanations, headline-grounded Q&A, and text/image/PDF playground.
- **Working locally:** saved articles, a single local learner profile, and
  completed Academy-topic tracking. AI Discover and AI Radar use simple headline
  keyword rules. Story explanations and Mentor responses use learner profile
  context. Briefings support daily/weekly windows and manual email when SMTP
  settings are present.
- **Knowledge Engine:** headline metadata can be embedded into a persistent
  SQLite-backed vector index and retrieved semantically. The LangGraph research
  workflow uses the local MCP vector-search tool and returns linked headline sources.
- **Agent workflow:** Discovery, Analysis, Verification, and Learning specialist
  nodes run sequentially with conditional routing, using LangChain chains and one
  Gemini model. This is a multi-role workflow prototype, not independent autonomous
  agents or a tool-using agent.
- **MCP:** a stdio server exposes read-only keyword headline search, vector archive
  search, and latest-headline tools to MCP-compatible clients.
- **Learning/experimentation prototypes:** AI Playground also includes plan-only
  agent prompts; they do not execute tools.
- **Recommendations:** My Curio matches saved interests to headline keywords.
- **Prototype limitations:** the index contains headline metadata, not article
  bodies. Verification checks model output against retrieved headlines and is not
  independent fact-checking. The vector table stores JSON embeddings in SQLite and
  uses a simple cosine scan, not a scale-optimized vector database. Trend counts
  are not comprehensive industry measurements.
- **Not implemented yet:** scheduled refresh in this repository, audio/video
  workflows, user accounts, cloud sync, analytics, and scheduled email delivery.

## Phase 0: Foundation
- Separate fetching, AI processing, persistence, and email delivery
- Add tests and CI
- Create the Streamlit MVP

## Phase 1: AI Newspaper
- Scheduled ingestion
- Article deduplication
- Search and filtering
- Personalized briefing dashboard

## Phase 2: AI Literacy
- Skill-level explanations
- Structured learning prompts

## Phase 3: Knowledge Engine
- **Prototype built:** Gemini embeddings, SQLite vector search, MCP-backed RAG
- **Next:** index licensed/full-text sources and evaluate retrieval quality

## Phase 4: Autonomous Agent
- Tool selection
- Iterative research
- **Status:** not implemented; Playground agent planning is plan-only

## Phase 5: Agentic Workflows
- **Prototype built:** LangGraph conditional routing and specialist research steps
- **Next:** durable memory and workflow evaluation

## Phase 6: Multi-Agent System
- **Prototype built:** sequential Discovery, Analysis, Verification, and Learning
  roles using a shared model
- **Next:** evaluate whether independent agents improve results; add roles only if
  evidence supports the added complexity

## Phase 7: Multimodal AI
- Image, audio, video, and document experiences

## Phase 8: Learning Platform
- Playground
- Mentor
- Personalized pathways

## Phase 9: Business Pilot
- Authentication
- Analytics
- Security
- Reliability
- Subscriber experience
