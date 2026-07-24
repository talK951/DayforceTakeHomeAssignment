# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Run from `api_src/` (the app's working directory, since SQLite path and prompt file are resolved relative to it):

```bash
# activate the venv first
source ../venv/Scripts/activate      # Git Bash
..\venv\Scripts\Activate.ps1         # PowerShell

pip install -r ../requirements.txt

uvicorn main:app --reload            # start the API on http://localhost:8000
```

Generate the synthetic dataset (writes `data_generation_script/data.json`, fixed seed 42, run from `data_generation_script/`):
```bash
python data_generator.py
```

Run unit tests (from the project root; uses stdlib `unittest`, no extra dependencies):
```bash
python -m unittest tests.unit_tests -v
```
`tests/unit_tests.py` tests `DatabaseManager.search_incidents` query-building/filtering logic against an isolated in-memory SQLite DB — it bypasses `DatabaseManager.__init__` via `DatabaseManager.__new__` and manually wires up `connection`/`cursor` to `sqlite3.connect(":memory:")` so tests never touch the real `incidents.db` file.

No linter or build step exists yet.

## Architecture

This is a FastAPI incident-triage API (migrated from an earlier Flask version) with four endpoints: `POST /ingest`, `GET /search`, `GET /incidents/{id}`, `POST /assist`, plus `GET /debug/trace/{correlation_id}`. All routing lives in `api_src/main.py`; it is a thin layer that only parses request params and delegates to three collaborator classes:

- **`database_manager.py`** (`DatabaseManager`) — the only place that touches SQLite (`incidents.db`). Owns the `incidents` table schema (with `CHECK` constraints restricting `environment` to dev/qa/stage/prod and `severity` to low/medium/high/critical), idempotent inserts (`INSERT OR IGNORE` keyed on `id`), and `search_incidents`, which builds a dynamic `WHERE` clause: the free-text `query` param is OR'd across `title`/`description`/`resolution_summary`; each filter key (`environment`, `service`, `severity`, `tags`) OR's together its own multiple values, and different filter keys are AND'd together. `tags` is stored as a comma-joined string, not a JSON array.
- **`incident_agent.py`** (`IncidentAgent`) — the `/assist` LLM flow. Receives its callable dependencies via a `tools` dict at construction (`tools["search"]` is literally `db_manager.search_incidents`), which is what makes `/assist` and `/search` share the exact same retrieval code path (a hard requirement from the project spec — see `docs/` if present). Calls the Anthropic Messages API (model/max_tokens read from env vars `MODEL`/`MAX_TOKENS`), then `_parse_llm_response` strips markdown code fences and `json.loads`s the reply into a dict. Fails soft: returns `{"error": ...}` dicts (not exceptions) for a missing `ANTHROPIC_API_KEY` or any `anthropic.APIError` (auth/timeout/connection — 30s timeout is set on the call).
- **`log_manager.py`** (`LogManager`) — a singleton (`__new__`-based) providing correlation-ID-keyed observability. `self.logs` is `{correlation_id: [message, ...]}`. Every route generates its own `correlation_id` via `log_manager.get_correlation_id()` (a fresh `uuid4`, not read from a request header) and threads it through every log call for that request; `IncidentAgent.assist` does the same internally with its own `LogManager()` instance (safe because of the singleton). Every route also includes `correlation_id` in its response body, so `GET /debug/trace/{correlation_id}` is actually reachable by a caller without reading server logs.

`schemas.py` holds the Pydantic request models (`Incident`, `AssistRequest`); domain dicts elsewhere (search results, `get_incident_by_id`) are plain `dict`s, not typed models.

The LLM's system/instruction prompt is not inline in Python — it's loaded at `IncidentAgent.__init__` time from `api_src/incident_agent_prompt.md` (path resolved via `os.path.dirname(__file__)`), so prompt iteration doesn't require touching Python code.

## Known gaps

- `search_incidents`'s filter conditions use raw `LIKE '%value%'` substring matching, not exact-value matching. This causes false-positive matches whenever one filter value is a substring of another — e.g. filtering `service=service1` also returns `service10` rows, and filtering `tags=outage` also returns rows tagged `third-party-outage` (tags are a comma-joined string, matched by substring rather than by exact token). The existing unit tests don't catch this because the test fixture only uses non-overlapping values.
- `/search` returns full incident rows for every match with no `LIMIT`/top-N cap and no snippet/score shaping.
- No input validation beyond what the Pydantic models enforce; a malformed `/ingest` payload missing a required `Incident` field surfaces as FastAPI's default 422, but other failure modes (e.g. DB `CHECK` constraint violations) surface as raw 500s.
- `INSERT OR IGNORE` means idempotency has no update path: re-ingesting an existing `id` with changed fields silently no-ops rather than updating the row.
- Only `search_incidents` has unit test coverage; ingest, `/incidents/{id}`, `/assist`, and the LLM grounding rules are untested.
- `README.md`, `docs/AI-NOTES.md`, and `docs/TRADEOFFS.md` are present and filled in. Individual AI prompts are logged per-prompt under `prompts/prompt #N.md` rather than a single root-level `PROMPTS.md`.
