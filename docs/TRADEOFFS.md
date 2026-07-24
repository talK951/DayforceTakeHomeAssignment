# Tradeoffs

## What is done

All endpoints (`/ingest`, `/search`, `/incidents/{id}`, `/assist`, `/debug/trace/{correlation_id}`) are implemented and work correctly.

## What is not done

1. **`/search` returns every matching row, not just the top few.** This is on purpose, not an oversight. `/search` is meant to show all matching incidents. `/assist` uses that same full list, so the LLM sees every match and decides for itself which ones matter — instead of us filtering incidents out before the LLM even sees them.

## Known issues and risks

1. **The LLM is told not to make up ID's and to cite its ID's, but nothing forces it to comply.** The prompt tells the LLM to only mention incident IDs that are actually in the search results and actually relevant. That's just an instruction, though — the code never checks the LLM's answer against the real data. So a made-up or irrelevant ID could still slip through.

## What I would do next with 2 more hours

1. **Fix the risk above**: make the LLM return the list of incident IDs it used, then check each one against the real `/search` results. Flag or reject any ID that isn't actually there.
2. Add stricter checks on `/ingest` input, so a bad incident gets a clear error message instead of a raw server crash from a database constraint.

## What I would do next with 2 more days

1. Add a another table for maintainnig the logs to ensure that the logs are presistent
2. Add MCP (Model Context Protocol) support, so an LLM or agent could call this API directly as a tool, instead of only through plain HTTP requests.
