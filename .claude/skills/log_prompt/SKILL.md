---
name: log_prompt
description: Interactively asks questions to fill out a prompt-log template, then generates a markdown file documenting an AI tool prompt and its outcome. Use when the user wants to log/document a prompt they used with an AI tool (Cursor, Copilot, ChatGPT, etc.).
---

Ask the user the following questions one at a time (or a few at a time if they prefer), waiting for their answers:

1. **Tool used** — Which tool did you use? (Cursor, Copilot Chat, ChatGPT, etc.)
2. **Goal** — What were you trying to accomplish?
3. **Prompt** — Paste the exact prompt you used.
4. **Result summary** — What did the tool produce?
5. **What you kept** — What parts of the output did you keep as-is?
6. **What you changed manually** — What did you change by hand, and why?
7. **Follow-up prompt(s)** — Any follow-up prompts used (optional, paste if important)?
8. **Link to code/commit** — Optional link/reference.

Once all answers are collected, ask the user what number N to use for the filename (do not guess — the user tracks the numbering).

Then write a file to `prompts/prompt #N.md` (relative to the project root) with this exact structure:

```
* Tool used: <answer>
* Goal: <answer>
* Prompt (copy/paste):

    ```
    <answer>
    ```
* Result summary: <answer>
* What you kept: <answer>
* What you changed manually (and why): <answer>
* Any follow up prompt(s) (copy/paste if important): <answer>
* Link to code/commit (optional): <answer>
```

If the `prompts` folder does not exist yet, tell the user to create it rather than creating it yourself.
