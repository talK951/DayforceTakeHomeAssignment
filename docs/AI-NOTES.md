# AI Notes

## How I used AI across the build

I treated Claude Code as an execution engine, not a design engine. For nearly every piece of this project, the workflow was the same three steps:

1. I decided the behavior and constraints myself.
2. I wrote (or generated via `/prompt_generator`) a tightly-specified prompt that encoded those decisions.
3. Claude implemented exactly that spec.

Every notable piece of the architecture was a decision I made up front, not something Claude defaulted to on its own:

- A dependency-injected `tools` dict, so `/assist` and `/search` share one retrieval code path instead of two.
- A singleton `LogManager`, so every request gets a traceable correlation ID from a single shared log store.
- Filter logic that ORs multiple values *within* the same key but ANDs *across* different keys.
- `INSERT OR IGNORE` for idempotent ingest.
- Prompt text loaded from a `.md` file rather than inlined in Python, so prompt iteration doesn't require a code change.

**How AI was used at each stage:**

- **Scaffolding** — I specified each endpoint/class one at a time (stub routes first, then `DatabaseManager`'s schema and methods, then `IncidentAgent`, then `LogManager`), giving Claude exact signatures, field mappings, and explicit non-goals in the prompt. Claude filled in the implementation against that spec.
- **Refactors** — I made the call on when to refactor (turning `LogManager` into a singleton, splitting Pydantic models out of `main.py` once inlining them stopped scaling, migrating off Flask once it no longer satisfied the assignment's tech requirements). Claude executed each change after I'd defined the target design.
- **Docs** — Drafted by AI from the actual conversation history, then reviewed and corrected by me, including this file.
- **Debugging** — When something broke at runtime, I ran the app myself, reproduced the failure, and brought Claude the actual traceback. I did the testing; Claude explained the failure mechanism and proposed a fix, which I reviewed line by line before accepting it.

## Where AI output was wrong or weak

**1. Search filters silently returned zero results.**

I had specified that filters should combine with AND. Claude implemented that literally — including ANDing multiple *values under the same key* (e.g. `environment=dev AND environment=prod`), a condition no row can ever satisfy.

- *How I caught it (EDGE CASE):* I tested a multi-value filter against data I knew existed and got an empty result back.
- *Root cause:* my own spec hadn't distinguished "AND across different filter keys" from "OR within repeated values of the same key."
- *Fix:* I corrected the requirement and had Claude rebuild the query builder. I rejected its first rewrite for being unreadable and asked for a clearer version before accepting it.

**2. LLM response handling didn't match the SDK's actual return shape.**

The first `_invoke_llm` implementation returned the raw Anthropic `Message` object, which isn't JSON-serializable.

- *How I caught it:* I called the running endpoint and got a 500 with `TypeError: Object of type Message is not JSON serializable`.
- *Fix #1:* I had Claude switch to `.content[0].text`.
- *Second issue found on the next test run:* the model's reply came back wrapped in markdown code fences, so `/assist` was returning a JSON *string* containing JSON text, instead of parsed structured data.
- *Fix #2:* stripping the content to format followed by `json.loads`.

Both failures were found by exercising the live endpoint and reading the actual response bodies myself, not by reading the code and assuming it was correct.

## How I validated changes

I validated everything by running the server and hitting it with real requests — never by trusting generated code on inspection alone. I also added temporary print statements to confirm the real values of objects at runtime matched what I expected.

For every endpoint: run `uvicorn`, send a real HTTP request, read the actual JSON response and server logs/traceback myself before calling it done. When something failed, I brought Claude the exact traceback rather than a vague description — that specificity is what let the two bugs above get root-caused and fixed quickly instead of guessed at.

**Known gap:** there's no automated test suite yet beyond `search_incidents` (tracked in `TRADEOFFS.md`). That's the next validation gap to close.

## Effective prompt patterns

The core pattern: front-load my own design decisions into the prompt *before* any code gets written. Two workflows enforced this:

- **`/prompt_generator`** — run every non-trivial ask through this before implementation. It turns rough intent into a structured prompt (one-sentence goal, explicit bullet requirements, explicit non-goals) and — critically — asks *me* clarifying questions whenever the ask was ambiguous: How should duplicates be handled? How should `tags` serialize into a TEXT column? Should the LLM call return raw text or parsed JSON? What should happen on a missing API key vs. a timeout? Answering these myself before code existed meant the first implementation pass matched my actual intent far more often than when I described things loosely.
- **`/log_prompt`** — after each meaningful prompt, log the tool, goal, exact prompt text, what I kept vs. changed by hand, and why, to `prompts/prompt #N.md`. This is both the raw material for this project's prompt documentation and a forcing function: writing down exactly what I had to correct is how I noticed I was repeatedly asking for simpler, more readable code whenever Claude's first pass was over-engineered.
- **`code_quality_verifier`** — after implementation passes, I ran this skill against the changed directory as a read-only audit for unused imports/functions, duplicated logic, and unclear naming, separate from correctness review. It caught things a functional test wouldn't (e.g. leftover dead code, near-duplicate helper logic), and because it only reports findings without editing anything, I stayed in control of which fixes to actually apply and how.

Three habits beyond the three skills:

- Stating explicit non-goals kept generated code scoped to decisions I'd already made, instead of Claude filling gaps with its own assumptions.
- Describing *my own diagnosis* of a bug's root cause (not just the symptom) when asking for a fix consistently got a correct fix on the first try.
