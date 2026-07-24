* Tool used: Claude Code
* Goal: generate incident tickets for my dataset
* Prompt (copy/paste):

    ```
    The purpose of generate_ticket is to create a dataset of incident tickets and save them as JSON.

    Each ticket must include these fields:

    id, created_at, environment (dev/qa/stage/prod), service, severity
    title, description, resolution_summary, tags (array)
    generate_ticket already defines all the static option lists (enviroments, services, severity_options, title_options, description_options, resolution_options, tags, people) that should be randomly combined to build each ticket.

    Please:

    Iterate num_of_tickets times.
    On each iteration, build a ticket dict by randomly selecting one value from each relevant option list (environment, service, severity, title, description, resolution, and a random subset of tags).
    Append each ticket dict to an array called tickets.
    After the loop, write the tickets array to data.json.
    Notes:

    id should just be the current iteration count (assigned at creation time).
    created_at should be assigned at creation time (timestamp of when the ticket is generated).
    Use a seeded RNG for reproducibility.
    ```
* Result summary: Generated the body of `generate_ticket`: loops `num_of_tickets` times, builds a ticket dict per iteration using `random.choice`/`random.sample` over the predefined option lists, assigns `id` as the loop index and `created_at` as the current UTC timestamp, appends to a `tickets` list, and writes the list to `data.json` via `json.dump`.
* What you kept: All of it.
* What you changed manually (and why): Nothing changed. becuase it outputed the exact specification correctly as expected
