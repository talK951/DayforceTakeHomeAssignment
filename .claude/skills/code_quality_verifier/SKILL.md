---
name: code_quality_verifier
description: Audits a specified directory or file for code-quality issues, with a primary focus on unused and redundant code (dead code, duplicated logic, unreferenced symbols), and produces a prioritized report without modifying any files. Use when the user wants a code-quality/dead-code audit of a project or directory, distinct from a correctness-focused /code-review.
---

Audit the given path for code-quality issues and report findings. This skill is read-only: never edit, delete, or refactor any files. If the user wants fixes applied, tell them that's a separate follow-up action outside this skill's scope.

## Getting the target path

The path to analyze is provided as an argument. If no path was given, ask the user for one — do not guess a default scope (e.g. do not silently fall back to the whole repo or the current diff).

## What to analyze

Treat these as the primary, must-cover focus:

1. **Unused code**
   - Unused imports
   - Unused functions/methods (no call sites anywhere in the project, not just the target path)
   - Unreferenced variables
   - Dead branches / unreachable code (e.g. code after an unconditional `return`, conditions that can never be true)

2. **Redundant code**
   - Duplicated logic across files or functions that could reasonably be consolidated
   - Near-identical blocks of code
   - Multiple functions/methods that do the same thing under different names

Treat these as secondary — worth noting, but don't let them crowd out the primary focus above:

3. **General code-quality signals**
   - Overly complex functions (deep nesting, doing too many unrelated things)
   - Unclear naming
   - Inconsistent patterns within the same module (e.g. one function handles errors differently from its neighbors with no clear reason)

## What NOT to do

- Do not edit, delete, or refactor any code — this is analysis only.
- Do not run git commands, inspect commit history, or diff against a branch.
- Do not run tests.
- Do not flag pure style/formatting issues (indentation, quote style, line length) — that's a linter's job, not this skill's.

## How to investigate

Before flagging something as "unused," search the whole project (not just the target path) for references to it — a function unused within the target directory may still be called from elsewhere. Use search tools to confirm rather than assuming from a single file's contents.

## Output format

Produce a single structured report, findings ordered with the most impactful first (dead code and duplicated logic ahead of naming/complexity nits). For each finding include:

- **File path** and **line number(s)**
- A **one-sentence description** of the problem
- **Why it matters** (e.g. "dead weight — safe to delete," "risk of divergent duplicate logic if only one copy gets fixed later")

Group findings under headings by category (Unused code / Redundant code / General code-quality) so the primary-focus issues are easy to scan first. If nothing significant is found in a category, say so briefly rather than omitting the section silently.
