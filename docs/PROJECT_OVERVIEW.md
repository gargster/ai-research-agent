# AI Research Agent

## Project goal

Build a personal research assistant that accepts a question, searches the web, reads relevant pages, and produces a report with links supporting its important claims. Users should be able to inspect the evidence and revisit previous reports.

## Planned stack

| Component | Choice | Role |
| --- | --- | --- |
| Research engine | Python | Coordinate planning, search, reading and reporting |
| Backend | FastAPI | Expose research and history endpoints |
| Frontend | React with Vite | Submit questions and display progress, reports and sources |
| Database | MySQL with SQLAlchemy | Persist sessions, sources, evidence, steps and reports |
| External services | LLM and web search APIs | Plan searches, analyze evidence and generate reports |
| Page extraction | Trafilatura | Extract readable page text |
| Tests | pytest | Verify pipeline behavior and API contracts |

## Architecture and separation of concerns

Use a layered architecture inspired by MVC. React provides the views, FastAPI routes act as controllers, and SQLAlchemy models represent persisted data. Research logic and external integrations live in separate modules so the CLI and API can share the same workflow.

| Area | Location | Responsibility | Introduced |
| --- | --- | --- | --- |
| View | `frontend/src/` | React pages and components, including progress and reports | Phase 3 |
| Controller | `backend/app/api/` | Validate HTTP input, call application logic and return responses | Phase 2 |
| Model | `backend/app/models/` | SQLAlchemy entities and relationships for MySQL | Phase 4 |
| Schema | `backend/app/schemas/` | Pydantic data contracts for workflow and API boundaries | Phase 1 |
| Agent | `backend/app/agent/` | Plan, search, read, extract evidence and produce checked reports | Phase 1 |
| Service | `backend/app/services/` | Adapters for external LLM and search providers | Phase 1 |
| Entry point | `backend/app/cli.py` | Accept CLI input and display or save results | Phase 1 |

The CLI and future HTTP controllers call the same research orchestrator. Controllers stay thin, and agent modules have no dependency on FastAPI, React or database models. Pydantic schemas describe data in transit and can be used before database persistence exists. Database access belongs in a separate persistence layer when MySQL is introduced.

### Target structure

```text
backend/
  app/
    cli.py
    config.py
    schemas/       # Pydantic contracts, Phase 1
    agent/         # Research workflow, Phase 1
    services/      # External provider adapters, Phase 1
    api/           # FastAPI controllers, Phase 2
    models/        # SQLAlchemy models, Phase 4
    repositories/  # Database access, Phase 4
  tests/
frontend/          # React views, Phase 3
```

This is the target structure across phases. Create each area when its phase needs it.

## Research workflow

1. Interpret the question and plan targeted search queries.
2. Search, deduplicate results and select relevant pages.
3. Read pages and record retrieval outcomes.
4. Extract facts with supporting passages and source identifiers.
5. Synthesize a report with citations and note gaps or disagreements.
6. Check citation references and evidence support.
7. Save the session and expose its report, sources and steps in the UI.

The Python orchestrator owns the workflow. An LLM helps with interpretation and synthesis, while application code controls tool calls and validates structured outputs.

## Application views

- **Research:** Question form and start button.
- **Progress:** Current stage and completed steps.
- **Report:** Summary, findings, comparisons, limitations and clickable citations.
- **History:** Saved sessions with status and links to reports.
- **Evidence:** Source passages associated with findings.

## Data model

| Table | Main fields |
| --- | --- |
| `research_sessions` | ID, question, status, timestamps, error message |
| `sources` | ID, session ID, title, URL, extracted text, retrieval status and time |
| `evidence` | ID, source ID, claim, supporting excerpt |
| `reports` | ID, session ID, report content, creation time |
| `research_steps` | ID, session ID, stage, status, structured output, timestamps |

A session has many sources and steps. Each source may have many evidence records. A session has a report once generation succeeds.

## Planned API

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/research` | Start a session |
| GET | `/api/research` | List history |
| GET | `/api/research/{id}` | Get status |
| GET | `/api/research/{id}/report` | Get the report |
| GET | `/api/research/{id}/sources` | Inspect sources and evidence |
| GET | `/api/research/{id}/steps` | Inspect workflow steps |

## Development roadmap

| Phase | Deliverable |
| --- | --- |
| 1 | Working command-line research pipeline with cited Markdown output |
| 2 | FastAPI endpoints and session progress |
| 3 | React form, progress, report and source views |
| 4 | MySQL persistence, migrations and history |
| 5 | Evidence inspection, disagreement reporting and citation support checks |
| 6 | Caching, evaluation, cost and latency measurement, documentation |

Start with the CLI to validate research quality before building the interface. See the [Phase 1 roadmap](PHASE_1_ROADMAP.md) for the sequence and [Phase 1 development tickets](PHASE_1_TICKETS.md) for implementation details and acceptance criteria.

## Quality goals

- Important claims link to collected evidence and original pages.
- Failed searches and unavailable pages are recorded and handled gracefully.
- Missing or conflicting evidence is made explicit.
- Research runs have bounded query and page counts to manage time and cost.
- Evaluation measures citation validity, support, coverage, latency and usage.
