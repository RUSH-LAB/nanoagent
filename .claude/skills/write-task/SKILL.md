---
name: write-task
description: Write one benchmark task in tasks/<task>/ from scratch, its skill and 5 natural use cases with code-computed verifiers. Use when asked to write, create or fix a task.
---

# Write a task

The argument is the task name `<task>`. Follow README.md's "A task" rule exactly; it wins over anything here. The examples below belong to an imaginary task (scaling a recipe), not to any real one.

## What a task is

A task is one skill and exactly 5 use cases, each with its own verifier. The skill tells an agent how to do one kind of job. A use case is a message a real person might send that needs that job done, and its verifier is a small program that decides, from what the agent replied and left in its workspace, whether the result is right.

```
tasks/<task>/
  skill/<name>/SKILL.md          the skill
  skill/<name>/tools/...         general programs the skill gives the agent (optional)
  env/                           the Python environment every run gets: .python-version, pyproject.toml, uv.lock
  use-cases/NNN.json             001 to 005
  use-cases/files/NNN/...        the files case NNN's workspace starts with (optional)
  verifiers/verifier_NNN.py      one per case
```

Each `use-cases/NNN.json` holds exactly `{"prompt": <the whole message the agent gets>, "verifier": "verifiers/verifier_NNN.py"}`, plus, only when needed, `"files": {"<workspace path>": "use-cases/files/NNN/<file>"}` (copied into the workspace before the agent starts; the workspace path is relative) and `"hosts": ["<hostname>", ...]` (the only internet hosts the run may reach; none by default).

## 1. The skill

Write `tasks/<task>/skill/<name>/SKILL.md` the way a person writes instructions for a colleague:

- Frontmatter: exactly `name` and a one-line `description` of 30 to 200 characters.
- Plain English: the steps and every rule that decides the answer (rounding, ties, order, edge cases).
- General: it holds no data or answer of any use case.
- An exact statement of the result, in one canonical form wherever several are possible: what the final reply must hold, always as the answer between `<answer>` and `</answer>` at its end, so it can be parsed for certain (e.g. "end the reply with `<answer>`, then `Serves: 6` and one `ingredient: amount unit` line per ingredient, then `</answer>`"), and which workspace files must exist (name, columns, order, number format) or must not change. The verifier checks exactly this and nothing else.
- It may give the agent tools: general programs of any kind (a Python script, a shell script, any executable) in `skill/<name>/tools/`, e.g. `tools/convert_units.py`. A tool works for any use case and holds no case data. SKILL.md says in plain English what each tool does and how to run it. The runner installs the whole skill folder, file modes kept, and the packages a tool needs go in `env/`.

The task also needs `env/`, a self-contained Python environment every run gets, preinstalled before the agent starts, so the agent never spends effort setting it up: `.python-version` with the exact Python (e.g. `3.13.17`), and `pyproject.toml` whose `dependencies` list exactly the packages the skill's tools or the job need (often none), locked by running `uv lock` in `env/`.

## 2. The user prompts

Write each prompt as a real person would type it to an assistant:

- Plain human language: no code, no JSON, CSV or YAML, no formulas or rule strings, no file listings, Markdown tables, headings, bullets or code blocks.
- Small data told in words ("I want to make my lasagna for 10 instead of 4; it uses 500 g of pasta and two cans of tomatoes"). Anything a person would attach is a starting file the prompt mentions naturally ("my recipe is in this folder").
- Never names the skill and never restates a rule the skill decides (the rounding, the tie-break). Hinting at the situation ("some of these are in cups") is fine.
- One clear request, asking for the result as a person would ("how much of each do I need?", "save the new recipe as recipe.txt"), matching the skill's form.
- Vary phrasing, length and detail across the five: a terse one-liner, a chatty paragraph, a forwarded message, a file to open.
- The five differ in substance, not just in numbers: a typical case, edge cases (an empty result, zero, a tie, a boundary) and a tricky rule that decides the answer.

## 3. Expected outputs

- Compute each case's EXPECTED with a program you trust, run on exactly the input the prompt states, and check it; never guess it, never ask a model, never work it out by hand. Keep that program outside the repository (e.g. in `/tmp`).
- The answer is unique, or the verifier accepts every answer the skill allows.
- No live data (weather, prices, today's date): freeze it in a starting file or drop the case.

## 4. The verifiers

Write `tasks/<task>/verifiers/verifier_001.py` … `005.py`, each defining the case's `EXPECTED = ...` and `def check(run):`, returning `{"correct": bool, "reason": str}`. A verifier may import whatever it needs; code the five share can live in any module beside them in `verifiers/`.

`run` is the run's folder:

- `run / "workspace"` holds the files the agent left, untouched.
- `run / "transcript.json"` is `{"entries": [...]}`, every entry of the run in time order, each `{"t": ..., "type": ..., "content": ...}`. The final reply is the `"content"` of the last entry with `"type": "assistant_message"` (README.md shows the code); other types include `user_prompt`, `assistant_tool_call` and `tool_result`.

Rules:

- Deterministic: no model, network, clock or randomness.
- Parse strictly, then compare to EXPECTED. Check only what the skill states: in a reply, exactly the stated lines inside the last `<answer>` block of the final reply, whitespace and blank lines ignored, whatever text is outside it; in a CSV, the exact header and rows, whitespace around cells, a BOM and blank lines ignored; row order only where the skill fixes it.
- The reason names the first mismatch.
- Read nothing outside the run folder and the task's own files.

## 5. Validate

Before committing, check with code, not by eye:
- Each verifier says right for a run whose reply and workspace follow the skill's answer statement literally, and also with free text around the answer block or extra spaces.
- Each verifier says wrong for the same run with one value changed.
- No prompt contains code or machine syntax: no braces, `=`, `;`, `|`, `>`, tables, code blocks or bullet lists.
- There are exactly 5 use cases, and none names the skill.

Then reread the skill and every prompt against the checklist.

## 6. Checklist before committing

Every box must hold; step 5 checks the ones code can check.

Task
- [ ] Written to `tasks/<task>/` in the layout above, with `env/.python-version`, `env/pyproject.toml` and `env/uv.lock` pinning the Python and every package the skill's tools or the job need.
- [ ] Exactly 5 use cases that differ in substance (a typical case, edge cases, a tricky rule), not just numbers.

Skill
- [ ] Plain English, general: no data or answers of any use case.
- [ ] States exactly what the final reply's `<answer>` block must hold.
- [ ] States exactly which workspace files must exist (name, columns, order, number format) and which must not change, if that matters.
- [ ] Any tools it brings are in `tools/`, general, hold no case data and are described in SKILL.md in plain English.

User prompt
- [ ] Plain human language: no code, data syntax, formulas, rule strings, listings, tables, headings or code blocks.
- [ ] Never names the skill; does not restate rules the skill decides.
- [ ] Self-contained: small data in words; attachments as starting files mentioned naturally.
- [ ] One clear request.

Expected output and verifier
- [ ] EXPECTED is computed by a program you trust and checked, never guessed, by a model or by hand.
- [ ] The answer is unique, or the verifier accepts every answer the skill allows.
- [ ] Every use case has its own verifier with EXPECTED and `check(run)`.
- [ ] `check(run)` is deterministic: no model, network, clock or randomness.
- [ ] `check(run)` checks only what the skill states; its reason names the first mismatch.
- [ ] No live data.

Validation
- [ ] Each verifier accepts a run that follows the skill's answer statement literally, also with free text around the answer block, and rejects it with one value changed.
- [ ] No prompt contains code or machine syntax; exactly 5 use cases, none naming the skill.
- [ ] Any Python tools the skill brings pass `uv run ruff check .`.
