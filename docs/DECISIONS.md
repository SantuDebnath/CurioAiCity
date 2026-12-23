# Engineering Decisions

## ADR-001: Preserve the existing AI News Agent

The original repository remains untouched. CurioAI City is a new repository and will
reuse the working concepts before gradually replacing implementation details.

## ADR-002: Start with SQLite

SQLite is sufficient for a local prototype and has no separate hosting dependency.
The database adapter can later be replaced with a hosted database.

## ADR-003: Use Streamlit for the MVP

Streamlit prioritizes fast iteration and already matches the user's Python-first
development environment.

## ADR-004: Keep agents out of the foundation

The news ingestion, briefing, and delivery responsibilities are separated before
introducing agent frameworks or multi-agent orchestration.

## ADR-005: Add an evaluated, local agent-workflow prototype

The Knowledge Engine prototype now uses Gemini embeddings with a local SQLite vector
index, and the research path is orchestrated by LangGraph with LangChain model chains.
The graph retrieves through a read-only local MCP server. Specialist roles share one
model and execute sequentially; this keeps the implementation inspectable while
providing a baseline to evaluate before adding independent agents or more framework
complexity. The current index stores headline metadata only.
