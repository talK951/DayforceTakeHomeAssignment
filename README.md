# Incident Triage Agent

A FastAPI service for ingesting, searching, and triaging incident tickets, with an LLM-backed `/assist` endpoint.

## Setup

```bash
# from the project root
python -m venv venv
source venv/Scripts/activate      # Git Bash
# venv\Scripts\Activate.ps1    # PowerShell

pip install -r requirements.txt
```

Create a `.env` file in `root folder` with:
```
ANTHROPIC_API_KEY=your-anthropic-api-key
MODEL=claude-haiku-4-5
MAX_TOKENS=1024
PORT=8000
NUM_OF_TICKETS_TO_GENERATE=500
```

## How to generate data

The synthetic dataset generator produces 500 incident tickets with a fixed random seed (repeatable categorical fields).

```bash
cd data_generation_script
python data_generator.py
```

This writes `data.json` to that same folder. Use its contents as the body for `/ingest` (see below).

## How to start

```bash
cd api_src
uvicorn main:app --reload
```

The API is available at `http://localhost:8000`.


## How to ingest

`POST /ingest` accepts a JSON array of incident objects and inserts them into the database. Running it again with the same `id`s is a no-op for those rows (idempotent).

```bash
curl -X POST http://localhost:{PORT}/ingest \
  -H "Content-Type: application/json" \
  -d '[
    {
      "id": 0,
      "created_at": "2026-07-22T22:31:03.830823+00:00",
      "environment": "dev",
      "service": "service1",
      "severity": "high",
      "title": "Error in application",
      "description": "Error logs show repeated stack traces.",
      "resolution_summary": "Fixed the bug",
      "tags": []
    }
  ]'
```

Response:
```json
{ "skipped_incidents": 0, "inserted_incidents": 1 }
```

To ingest the full generated dataset, POST the contents of `data_generation_script/data.json` as the request body.

## How to search

`GET /search` supports a free-text query (`q`) and optional repeatable filters (`environment`, `service`, `severity`, `tags`).

```bash
curl "http://localhost:{PORT}/search?q=Error&environment=dev&severity=high"
```

Multiple values for the same filter:
```bash
curl "http://localhost:{PORT}/search?environment=dev&environment=prod"
```

Response:
```json
{ "count": 1, "results": [ { "id": 0, "title": "...", "...": "..." } ] }
```

Fetch a single incident by id:
```bash
curl http://localhost:{PORT}/incidents/0
```

## How to call assist

`POST /assist` takes a `question` in the JSON body and the same optional filters as `/search`, passed as query params.

```bash
curl -X POST "http://localhost:{PORT}/assist?environment=prod&severity=critical" \
  -H "Content-Type: application/json" \
  -d '{"question": "Why are prod services unresponsive?"}'
```

Response is a JSON object with `relevant_incidents` (ids + reasons), `next_steps`, and `customer_response`.

## Debugging a request

Each request logs a `correlation_id`-tagged trace internally. To inspect one (requires knowing the id from server logs):
```bash
curl http://localhost:{PORT}/debug/trace/<correlation_id>
```

## How to run tests

Unit tests use Python's built-in `unittest` (no extra dependencies) and run against an isolated in-memory SQLite database, not your real `incidents.db`.

From the project root:
```bash
python unit_tests.py
```
