# Phase 1 — Command-line research agent

For implementation-ready tasks, module contracts and ticket-level acceptance criteria, see [Phase 1 development tickets](PHASE_1_TICKETS.md).

## Objective

Build a Python CLI that accepts one research question, searches the web, reads selected pages and writes a Markdown report with citations to original sources. This phase establishes the reusable research engine for the later FastAPI and React application.

## Architecture boundary

Phase 1 implements the schema, agent, service and CLI areas of the MVC-inspired layered architecture described in the [project overview](PROJECT_OVERVIEW.md). The CLI calls the orchestrator, which uses agent modules and provider adapters. Pydantic schemas carry data between them. Keep the research engine independent of HTTP and database code.

FastAPI controllers in `api/` arrive in Phase 2, React views in Phase 3, and SQLAlchemy models and repositories in Phase 4. Create those areas when needed.

## Scope and starting defaults

- One question per invocation.
- Generate 3–5 search queries and read up to 8 relevant pages.
- Use one LLM provider and one search provider through replaceable service interfaces.
- Save the report and a structured record of sources and steps locally.
- Use in-memory workflow state during execution. MySQL, the web API and the UI arrive in later phases.
- Treat limits as configurable starting values and revise them after measuring quality and cost.

## Proposed files

```text
backend/
  app/
    __init__.py
    cli.py
    config.py
    schemas/
      __init__.py
      research.py
    agent/
      __init__.py
      planner.py
      searcher.py
      reader.py
      extractor.py
      reporter.py
      verifier.py
      orchestrator.py
    services/
      __init__.py
      llm_service.py
      search_service.py
  tests/
  .env.example
  pyproject.toml
outputs/
```

## Implementation sequence

### 1. Establish the Python project

Create the backend package, dependency configuration and test directory. Configure environment-based settings for provider credentials, model name, query and page limits, request timeouts and output directory. Document required settings in `.env.example` with placeholder values. Exclude local credentials and generated outputs from version control.

**Done when** the package imports, configuration validates and a basic pytest test passes.

### 2. Define shared data structures

Use Pydantic models in `schemas/research.py` for the objects passed between stages. Export the public contracts from `schemas/__init__.py` for consistent imports.

| Object | Fields |
| --- | --- |
| Research plan | Question, topic, dimensions, search queries |
| Search result | Title, URL, snippet, originating query |
| Source | Run-local ID, title, URL, text, retrieval status, timestamp |
| Evidence | Source ID, claim, supporting excerpt |
| Report | Summary, findings with source IDs, limitations, source list |
| Step record | Stage, status, timing, error if applicable |

Validate LLM responses against these models. Keep identifiers stable throughout a run so citations can be resolved.

**Done when** tests cover valid and invalid structured data.

### 3. Connect the LLM service and planner

Implement a provider adapter for structured LLM responses. Give the planner the question and ask it to identify the requested dimensions and generate focused search queries. Reject empty plans, cap query counts and allow a bounded retry for malformed responses.

**Done when** a sample question produces a valid plan and tests can substitute a fake LLM response.

### 4. Implement web search

Choose a search provider after checking its pricing and available quota. Implement a search adapter that returns normalized results. Combine results across queries, deduplicate URLs and select relevant pages with a preference for original documentation and announcements where appropriate. Preserve the originating query.

Record failed searches and continue when other queries yield useful results. Use bounded retries for temporary failures.

**Done when** mocked search results are normalized and deduplicated, and an optional live run returns usable links.

### 5. Read selected pages

Fetch selected pages with time and size limits and extract readable text using Trafilatura. Record successful and failed retrievals. Continue to the next candidate if a page is unavailable or yields no useful text. Treat page text as material to analyze and keep workflow decisions in application code.

**Done when** tests cover successful extraction, timeout and empty content.

### 6. Extract evidence

Send relevant page passages and source IDs to the LLM. Request concise claims and supporting excerpts. Check that source IDs exist and that quoted excerpts appear in the extracted text, allowing for whitespace normalization. Discard or flag unsupported entries.

**Done when** each accepted evidence record points to a collected source and a matching passage.

### 7. Generate and check the report

Generate a structured report using the question and accepted evidence. Include an executive summary, key findings, comparison where useful, limitations and sources. Render citations as numbered links to original URLs.

Check that every cited ID exists and each important factual finding has evidence. An optional second LLM pass can assess whether evidence supports a claim. Flag uncertain support or disagreements and avoid asserting unsupported conclusions. Automated checks cannot guarantee factual accuracy.

**Done when** tests detect unknown citations and findings without evidence, and Markdown links resolve to the intended source records.

### 8. Coordinate the pipeline

Implement the orchestrator in this order.

```text
Question → Plan → Search → Read → Extract evidence → Report → Verify
```

Record stage status and duration. Continue after individual source failures where enough evidence remains. If evidence is insufficient, return a clear incomplete outcome. Surface provider errors without exposing credentials.

**Done when** a test runs the entire workflow with fake providers, including a partial failure and an insufficient-evidence case.

### 9. Add the CLI and local output

Support a question argument and an interactive prompt. Print progress and the report location. Save a Markdown report plus a JSON record containing the plan, sources, evidence and step outcomes. Use a unique run directory for each execution.

Example planned invocation from `backend` after installation.

```powershell
python -m app.cli "Compare three popular AI coding assistants"
```

**Done when** a user can run the command and inspect the report and supporting records.

### 10. Test and document

Run unit tests with fake external services so the suite needs no paid API calls. Add an opt-in live smoke test for a real question. Document setup, credentials, invocation, output files and known limitations. Record usage and elapsed time where provider responses make them available.

## Acceptance checklist

- [ ] A question produces a valid research plan.
- [ ] Search results are deduplicated and selected within configured limits.
- [ ] Readable text and retrieval failures are recorded.
- [ ] Evidence references collected sources and matching passages.
- [ ] Reports contain clickable citations and identify material gaps.
- [ ] Invalid citations and missing evidence are detected.
- [ ] The CLI writes Markdown and structured JSON per run.
- [ ] Offline tests cover the happy path and common failures.
- [ ] Setup and a live smoke-test procedure are documented.

## Decisions deferred to later phases

FastAPI endpoints, background job handling, React views, MySQL persistence, migrations and benchmark dashboards follow once the CLI works. Keep provider interfaces and pipeline models reusable so those additions can call the same research engine.
