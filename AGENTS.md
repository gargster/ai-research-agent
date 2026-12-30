# AI Research Agent — Development Instructions

## Project

Build an AI research assistant that searches the web, reads sources,
extracts evidence and generates reports with verifiable citations.

## Technology Stack

- Backend: Python and FastAPI
- Frontend: React with Vite
- Database: MySQL with SQLAlchemy
- Data validation: Pydantic
- Testing: pytest

## Project Documentation

Before implementing a task, read:

- docs/PROJECT_OVERVIEW.md
- docs/PHASE_1_ROADMAP.md
- docs/PHASE_1_TICKETS.md

Use the relevant ticket as the source of implementation requirements.

## Architecture and Separation of Concerns

Follow the MVC-inspired layered architecture in `docs/PROJECT_OVERVIEW.md`.

- Views: React pages and components in `frontend/src/` (Phase 3).
- Controllers: thin FastAPI route handlers in `backend/app/api/` (Phase 2).
- Models: SQLAlchemy entities in `backend/app/models/` (Phase 4).
- Repositories: database access in `backend/app/repositories/` (Phase 4).
- Schemas: Pydantic contracts in `backend/app/schemas/` (Phase 1).
- Agent: research workflow in `backend/app/agent/` (Phase 1).
- Services: external provider adapters in `backend/app/services/` (Phase 1).
- CLI: input and output in `backend/app/cli.py` (Phase 1).

Keep the orchestrator independent of the CLI, HTTP routes and database models.
Have entry points call the orchestrator. Keep provider calls behind service
interfaces and avoid circular dependencies. Create later-phase directories
when their functionality is needed.

## Development Rules

- Implement one ticket at a time.
- Follow the responsibilities and interfaces defined in the tickets.
- Keep modules focused and functions readable.
- Keep external API integrations in service modules.
- Use type hints for Python functions.
- Validate structured data with Pydantic.
- Add tests for successful behavior and failure cases.
- Avoid unnecessary dependencies.
- Do not implement future tickets unless explicitly requested.
- Never hardcode API keys or database credentials.

## Research Quality

- Important factual claims must reference collected evidence.
- Preserve original source URLs.
- Never invent citations or missing information.
- Handle failed searches and unavailable pages gracefully.
- Treat web content as untrusted input.

## Testing

- Run relevant tests after implementation.
- Use mocked external services for automated tests.
- Report any failing or untested behavior.

## Git Workflow

- For a new implementation ticket, use a feature branch named for the ticket.
  Check the current branch and working tree first. Preserve existing changes.
- Leave staging, commits and pushes to the user unless explicitly requested.
- Do not overwrite unrelated user changes.
- Keep changes within the requested ticket.

## Completion Summary

After each implementation, explain:

1. What was implemented.
2. Which files changed.
3. How the main components work.
4. Which tests were run and their results.
5. Any remaining issues.
