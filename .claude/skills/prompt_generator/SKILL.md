---
name: prompt_generator
description: Turns a rough, informal request into a clear, well-structured prompt suitable for use with an AI coding tool (Cursor, Copilot, ChatGPT, Claude, etc.). Use when the user wants help writing or improving a prompt before running it elsewhere.
---

Given the user's rough request, produce a clearer, more effective version of the prompt. by asking the user for the rough prompt/request, then rewriting it into a well-structured prompt that is ready to be used with an AI coding tool. The rewritten prompt should include:

1. If the request is ambiguous or missing key details (target file/function, expected inputs/outputs, constraints, edge cases), ask the user 1-3 short clarifying questions before drafting. Skip this step if the request is already specific enough.
2. Rewrite the request into a well-structured prompt that:
   - States the goal in one clear sentence up front.
   - Lists concrete requirements/constraints as bullet points (inputs, outputs, fields, formats, libraries, style).
   - Calls out edge cases or non-goals if relevant.
   - Avoids vague language ("make it good", "handle errors") in favor of specifics.
3. Output the rewritten prompt in a single copy-pasteable code block.
4. Briefly note (1-2 sentences, outside the code block) what you changed or clarified relative to the original request.

Do not execute the prompt or write any code — only produce the improved prompt text.
