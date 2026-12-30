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

- Do not commit or push unless explicitly requested.
- Do not overwrite unrelated user changes.
- Keep changes within the requested ticket.

## Completion Summary

After each implementation, explain:

1. What was implemented.
2. Which files changed.
3. How the main components work.
4. Which tests were run and their results.
5. Any remaining issues.