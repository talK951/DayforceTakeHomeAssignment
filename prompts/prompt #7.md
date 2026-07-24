* Tool used: Claude Code
* Goal: Draft and write the LLM instruction prompt for the incident-triage assistant to api_src/incident_agent_prompt.md, defining how the LLM should select relevant incidents, propose next steps, and draft a customer-facing response with grounding/safety rules.
* Prompt (copy/paste):

    ```
    This prompt is instructions for an LLM to do the following:

    Take in as input:

    a question from the user and list of candidates that will come in the following json structure:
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
      },

    Then using the question decide from all the given incidents The 3 to 5 most relevant incident IDs and why they are relevant

    Then write a simple short customer facing response to the question (add a simple structure for it).



    #### Grounding and safety rules (hard requirement)

    * Must cite the incident IDs used.
    * Must not invent incident details that are not in retrieved records.
    * If nothing relevant is found, say so and ask for more info.

    ---

    Follow-up: Add this prompt to the incident_agent_prompt.md file
    ```
* Result summary: Refined the rough prompt draft into a structured spec (adding the missing "next steps" checklist requirement from the assignment and a concrete JSON output schema), then wrote the final LLM instruction prompt to api_src/incident_agent_prompt.md — covering input shape, required JSON output shape (relevant_incidents with reasons, next_steps checklist, customer_response), and the grounding/safety rules (must cite real IDs, no invented details, explicit fallback behavior when nothing relevant is found).
* What you kept: Kept the generated prompt file as-is.
* What you changed manually (and why): No manual changes.