# Phase 1 — Development tickets

## How to use this guide

The [Phase 1 roadmap](PHASE_1_ROADMAP.md) describes the milestone. This guide breaks it into implementation tickets. Work in dependency order and check off each ticket after its acceptance criteria pass. Names and signatures below are proposed Python interfaces that can be adjusted together as implementation evolves.

The milestone is a CLI that accepts a question, researches it using web sources and an LLM, and saves a cited Markdown report with an inspectable JSON record. FastAPI, React and MySQL remain later phases.

## Architecture boundaries

Follow the MVC-inspired layers in the [project overview](PROJECT_OVERVIEW.md). In Phase 1, `cli.py` is the entry point, `schemas/` contains Pydantic contracts, `agent/` owns research workflow logic, and `services/` contains external provider adapters. The orchestrator must be callable without the CLI. HTTP controllers (`api/`), React views (`frontend/`), and persistence (`models/` and `repositories/`) belong to Phases 2, 3 and 4 respectively.

| Ticket | Deliverable | Depends on |
| --- | --- | --- |
| P1-01 | Python project and configuration | None |
| P1-02 | Shared data models | P1-01 |
| P1-03 | LLM adapter and planner | P1-02 |
| P1-04 | Search adapter and result selection | P1-02 |
| P1-05 | Page reader | P1-02, P1-04 |
| P1-06 | Evidence extraction | P1-03, P1-05 |
| P1-07 | Report generation and citation checks | P1-06 |
| P1-08 | Research orchestration | P1-03 through P1-07 |
| P1-09 | CLI and output files | P1-08 |
| P1-10 | End-to-end validation and setup documentation | P1-09 |

## P1-01 — Establish the Python project

**Goal** — A reproducible local environment with validated settings and a passing test.

**Files and responsibilities**

- `backend/pyproject.toml` defines package metadata, Python version, dependencies and pytest configuration.
- `backend/app/__init__.py`, `agent/__init__.py`, `services/__init__.py` and `schemas/__init__.py` establish packages.
- `backend/app/config.py` defines a `Settings` class using `pydantic-settings`.
- `backend/.env.example` lists placeholder configuration. Root `.gitignore` excludes local `.env` files, virtual environments, caches and generated outputs while allowing `.env.example`.
- `backend/tests/test_config.py` checks defaults and invalid values.

**Implementation**

1. Create a virtual environment and configure an editable install with a development dependency group or extra for pytest.
2. Define settings for LLM API key and model, search API key and provider, maximum queries, maximum successful pages, request timeout, maximum response bytes and output directory.
3. Use starting defaults of 5 queries and 8 successful pages. Require positive limits and timeouts. Load credentials only when a provider is invoked so offline tests can run without keys.
4. Choose an LLM provider and a search provider based on available credentials and quota. Record the choice in setup documentation. Keep provider-specific code in service adapters.

**Acceptance criteria**

- [ ] An editable install succeeds from `backend` in a fresh environment.
- [ ] `python -m pytest` discovers and passes configuration tests.
- [ ] Invalid limits fail validation with readable errors.
- [ ] Example configuration contains placeholders and local secrets are excluded from Git.

## P1-02 — Define shared data contracts

**Goal** — Every stage exchanges validated, serializable objects.

**Files and responsibilities**

- `backend/app/schemas/research.py` contains Pydantic models. `schemas/__init__.py` exports the public contracts for imports from `app.schemas`.
- `backend/tests/test_schemas.py` tests validation and JSON round trips.

**Implementation**

Define these models with explicit field types and sensible defaults.

| Model | Fields |
| --- | --- |
| `ResearchPlan` | `question`, `topic`, `dimensions: list[str]`, `queries: list[str]` |
| `SearchResult` | `title`, `url`, `snippet`, `queries: list[str]` |
| `Source` | `id`, `title`, `url`, `text`, `status`, `retrieved_at`, `error` |
| `Evidence` | `id`, `source_id`, `claim`, `excerpt` |
| `Finding` | `text`, `evidence_ids: list[int]` |
| `Report` | `summary`, `findings: list[Finding]`, `limitations: list[str]` |
| `StepRecord` | `name`, `status`, `started_at`, `duration_seconds`, `error` |
| `ResearchResult` | `question`, `status`, `plan`, `sources`, `evidence`, `report`, `steps` |

Use run-local integer IDs for sources and evidence. Make report and plan optional in a failed or incomplete result. Use timezone-aware timestamps. Define status values consistently, including successful and failed retrievals and completed, incomplete and failed runs. Include structured report content so citation links can be rendered from validated IDs.

**Acceptance criteria**

- [ ] Valid models round-trip through JSON.
- [ ] Empty questions and invalid status values are rejected.
- [ ] Required fields are enforced and optional failure fields serialize correctly.
- [ ] Tests cover representative success and failure records.
- [ ] Workflow schemas can be imported without FastAPI or SQLAlchemy dependencies.

## P1-03 — Implement the LLM adapter and planner

**Goal** — Turn a question into a validated research plan.

**Files and responsibilities**

- `backend/app/services/llm_service.py` defines an `LLMService` protocol and a provider implementation.
- `backend/app/agent/planner.py` implements `create_research_plan(question, llm, settings) -> ResearchPlan`.
- `backend/tests/test_planner.py` uses a fake LLM adapter.

**Implementation**

1. Define an async structured-response method on `LLMService` that accepts instructions, input and the expected Pydantic model. Return validated data and expose usage when available.
2. Prompt the planner to identify the topic and dimensions and produce focused, distinct queries. Preserve the original question in application code.
3. Remove blank and duplicate queries, enforce the configured maximum and reject an empty plan. Allow a bounded retry for invalid model output and surface a clear error after exhaustion.
4. Keep the adapter reusable for evidence extraction and reporting. Translate provider errors into application-level errors without recording credentials.

**Acceptance criteria**

- [ ] A fake response produces a valid plan with the original question.
- [ ] Duplicate queries are removed and the maximum is respected.
- [ ] Malformed output triggers the bounded retry and then a clear failure if still invalid.
- [ ] Tests run without network access or API keys.

## P1-04 — Implement search and result selection

**Goal** — Convert planned queries into a bounded, relevant set of candidate URLs.

**Files and responsibilities**

- `backend/app/services/search_service.py` defines `SearchService` and the selected provider adapter.
- `backend/app/agent/searcher.py` implements `search_web(queries, search, settings)` and `select_candidates(results, limit)`.
- `backend/tests/test_searcher.py` covers normalization, selection and failures.

**Implementation**

1. Map provider responses into `SearchResult` objects. Preserve all queries that returned a result.
2. Normalize URL fragments and obvious tracking parameters for deduplication while preserving the original destination. Merge duplicate query provenance.
3. Rank by provider relevance and query coverage. Prefer original sources where appropriate and avoid filling every slot from one domain when alternatives are relevant.
4. Collect more candidates than the successful-page limit to allow replacements for unreadable pages. Bound the candidate pool and search concurrency.
5. Retry temporary failures within a fixed limit. Record individual query failures and continue with successful queries.

**Acceptance criteria**

- [ ] Duplicate URLs produce one candidate with merged query provenance.
- [ ] Selection is deterministic for fixed input and respects the limit.
- [ ] One failed query does not discard successful results.
- [ ] All searches failing produces an explicit failure outcome.
- [ ] Tests use recorded fixtures or fake responses.

## P1-05 — Read and extract pages

**Goal** — Obtain usable text from selected URLs while recording failures.

**Files and responsibilities**

- `backend/app/agent/reader.py` implements `read_page(result, source_id, settings) -> Source` and a bounded multi-page reader.
- `backend/tests/test_reader.py` uses HTTP fixtures or a mock transport.

**Implementation**

1. Fetch pages with `httpx` using configured timeouts and response size limits. Check response status and content type.
2. Extract readable text with Trafilatura. Record retrieval time, title, URL and outcome.
3. Treat timeouts, unsupported content and empty extraction as failed source records. Continue to the next candidate until the page limit or candidate pool is exhausted.
4. Keep source IDs stable and retain failures for inspection. Treat retrieved text as evidence input and keep workflow control in Python.

**Acceptance criteria**

- [ ] A valid HTML fixture produces readable text and a successful source.
- [ ] Timeout, non-success response and empty extraction produce recorded failures.
- [ ] The reader continues after a failed page and respects the successful-page limit.
- [ ] Tests do not fetch real websites.

## P1-06 — Extract evidence from sources

**Goal** — Create traceable claims with passages from collected pages.

**Files and responsibilities**

- `backend/app/agent/extractor.py` implements `extract_evidence(question, sources, llm) -> list[Evidence]`.
- `backend/tests/test_extractor.py` tests passage matching and invalid references.

**Implementation**

1. Process successful sources in bounded chunks, retaining source IDs. Select question-relevant passages to keep requests within the model context and cost limits.
2. Ask for concise claims and verbatim supporting excerpts in structured output.
3. Check that each source ID exists and its excerpt appears in the source text after whitespace normalization. Assign evidence IDs in application code.
4. Reject or flag unmatched excerpts and record the reason. An exact excerpt match establishes provenance, while the relationship between the passage and claim still needs assessment.

**Acceptance criteria**

- [ ] Valid evidence references a successful source and a matching passage.
- [ ] Unknown source IDs and invented excerpts are rejected.
- [ ] Empty or failed sources are skipped.
- [ ] A run with no accepted evidence can be marked incomplete.

## P1-07 — Generate and verify the report

**Goal** — Produce a readable report whose findings resolve to collected evidence.

**Files and responsibilities**

- `backend/app/agent/reporter.py` implements `generate_report(question, evidence, llm) -> Report` and `render_markdown(report, evidence, sources) -> str`.
- `backend/app/agent/verifier.py` implements `verify_report(report, evidence, sources)` returning a validation result with issues.
- `backend/tests/test_reporter.py` and `test_verifier.py` cover rendering and reference checks.

**Implementation**

1. Request a summary, findings linked to evidence IDs and limitations. Ask the model to cite factual statements in the summary through corresponding findings or explicit evidence references if the schema is extended.
2. Validate every finding has known evidence IDs and each evidence record resolves to a successful source. Reject or revise invalid findings within a bounded attempt.
3. Render numbered links using the stored source URLs. Include an executive summary, findings, limitations and source list. Group multiple evidence records from the same source under one citation number.
4. Surface disagreements and missing information when present. An optional LLM support check can flag claims that go beyond the cited passage. Record uncertainty because reference checks alone cannot establish factual support.

**Acceptance criteria**

- [ ] Unknown evidence or source IDs fail validation.
- [ ] Findings without evidence are detected.
- [ ] Markdown links point to the correct original URLs with stable numbering.
- [ ] Limitations are visible when evidence is insufficient or conflicting.
- [ ] Tests distinguish valid references from unsupported claims requiring review.

## P1-08 — Coordinate the research workflow

**Goal** — Run all stages through one reusable entry point.

**Files and responsibilities**

- `backend/app/agent/orchestrator.py` implements `run_research(question, dependencies, settings) -> ResearchResult`.
- `backend/tests/test_orchestrator.py` exercises the pipeline with fake services.

**Implementation**

1. Execute planning, search, reading, extraction, reporting and verification in order. Inject services so tests and future API endpoints can reuse the same engine.
2. Record start time, duration, status and errors for each stage. Expose an optional progress callback for the future UI.
3. Continue after individual search or page failures when usable evidence remains. Mark the run incomplete if evidence cannot support a useful report. Mark unrecoverable provider or validation failures as failed with a readable reason.
4. Return the accumulated records even on failure where available. Avoid including credentials in errors or logs.

**Acceptance criteria**

- [ ] A fake-provider run completes through every stage in order.
- [ ] The orchestrator runs without importing the CLI, HTTP controllers or database models.
- [ ] A partial page failure still allows a supported report.
- [ ] No usable evidence yields an incomplete result without invented findings.
- [ ] Fatal errors produce a failed result with recorded stage details.
- [ ] Progress and timing records are available to callers.

## P1-09 — Add the CLI and save outputs

**Goal** — Run research from PowerShell and inspect the results on disk.

**Files and responsibilities**

- `backend/app/cli.py` parses arguments and calls the orchestrator.
- A small output helper writes `report.md` and `run.json` into a unique run directory.
- `backend/tests/test_cli.py` tests argument handling and file output using temporary directories.

**Implementation**

1. Support `python -m app.cli "Compare three popular AI coding assistants"` and an interactive prompt when no question is supplied.
2. Validate input, display stage progress and print the output directory. Use a timestamp plus unique identifier for the directory name.
3. Save the validated report as Markdown and the structured result as JSON. For failed or incomplete runs, save available diagnostics and clearly label the outcome.
4. Return a nonzero exit code for failed runs and document the exit behavior for incomplete runs.

**Acceptance criteria**

- [ ] Argument and interactive modes accept a valid question.
- [ ] Empty input produces a readable error.
- [ ] Completed runs write valid Markdown and JSON without overwriting previous runs.
- [ ] Failed runs preserve available diagnostics and return a nonzero exit code.
- [ ] Tests use temporary directories and fake services.

## P1-10 — Validate the milestone and document setup

**Goal** — Make Phase 1 repeatable for a new contributor.

**Files and responsibilities**

- `backend/tests/` contains offline unit and integration tests.
- Root `README.md` explains installation, configuration, CLI usage and output files.
- An opt-in smoke test or documented command exercises real providers when credentials are available.

**Implementation**

1. Run the full offline suite and add regression fixtures for invalid model output, search failures, unreadable pages and invalid citations.
2. Document environment setup, provider choices, credential placeholders, test commands and expected outputs.
3. Run a real smoke test when credentials and quota are available. Inspect several claims against their cited passages and record latency and usage when provided by the services.
4. Document limitations such as paywalled pages, extraction quality, changing web content and the limits of automated citation checks.

**Acceptance criteria**

- [ ] The offline suite passes without API credentials or network access.
- [ ] A clean setup can be followed from the README.
- [ ] The live smoke-test procedure is documented and its execution status is recorded.
- [ ] A sample report and its evidence can be inspected end to end.

## Phase 1 completion gate

Complete the milestone when the CLI produces a cited report and structured record, common failures are covered by tests, and setup is documented. Live provider validation requires credentials and available quota; record any untested integration explicitly. Use the [roadmap](PHASE_1_ROADMAP.md) to plan the next phase after this gate.
