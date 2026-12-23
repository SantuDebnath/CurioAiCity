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
