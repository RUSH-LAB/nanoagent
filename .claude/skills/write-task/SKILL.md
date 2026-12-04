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
  skill/<name>/SKILL.md          the skill (and its own resource files or tools, optional)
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
- An exact statement of the result, in one canonical form wherever several are possible: what the final reply must be (e.g. "reply with only the total", or "end with exactly these lines: `Serves: 6` then one `ingredient: amount unit` line per ingredient"), and which workspace files must exist (name, columns, order, number format) or must not change. The verifier checks exactly this and nothing else.
- It may bring its own general tools in its folder (e.g. `scripts/convert_units.py`), holding no case data and described in plain English; the runner installs the whole folder, file modes kept.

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

Write `tasks/<task>/verifiers/verifier_001.py` … `005.py`: standard-library Python holding only a docstring, imports, one `EXPECTED = ...` and `def check(run):` (optionally an `if __name__ == "__main__":` guard), returning `{"correct": bool, "reason": str}`. Generate the five from one template so they differ only in EXPECTED.

`run` is the run's folder:

- `run / "workspace"` holds the files the agent left, untouched.
- `run / "transcript.json"` is `{"entries": [...]}`, every entry of the run in time order, each `{"t": ..., "type": ..., "content": ...}`. The final reply is the `"content"` of the last entry with `"type": "assistant_message"` (README.md shows the code); other types include `user_prompt`, `assistant_tool_call` and `tool_result`.

Rules:

- Deterministic: no model, network, clock or randomness.
- Parse strictly, then compare to EXPECTED. Check only what the skill states, accepting only trivial decoration: in a reply, the stated lines at its end and in its order, with optional bullets, bold, backticks and code-fence lines around them; in a CSV, the exact header and rows, whitespace around cells, a BOM and blank lines ignored; row order only where the skill fixes it.
- The reason names the first mismatch.
- Read nothing outside the run folder, except a skill resource as `Path(__file__).parents[1] / "skill" / ...`.

## 5. Validate

From the project root, set `FORM` to the skill's answer statement, quoted verbatim, and fill in `right` (every valid form an agent may leave for EXPECTED: its first result, reply and workspace, built literally from `FORM`, the rest adding only trivial decoration, e.g. Markdown bullets and bold, a CSV with spaces and a BOM) and `wrong` (the same with one value changed), then run until it prints `ok`:

```bash
uv run python - <task> <<'PY'
import json, re, sys, tempfile
from pathlib import Path
sys.path.insert(0, "benchmark")
import plugins


FORM = """..."""  # the skill's answer statement, verbatim


def right(expected):  # a list of results, each {"reply": <final message>, "files": {<workspace path>: <text>}}
    return [{"reply": "...", "files": {}}]


def wrong(expected):  # one result with one value changed
    return {"reply": "...", "files": {}}


def folder(result):
    run = Path(tempfile.mkdtemp())
    (run / "workspace").mkdir()
    for name, text in result["files"].items():
        (run / "workspace" / name).parent.mkdir(parents=True, exist_ok=True)
        (run / "workspace" / name).write_text(text)
    entries = [{"t": 0, "type": "user_prompt", "content": "..."}, {"t": 1, "model_call": 1, "type": "assistant_message", "content": result["reply"]}]
    (run / "transcript.json").write_text(json.dumps({"entries": entries}))
    return run


task = sys.argv[1]
cases = plugins.use_cases(task)
assert [case.id for case in cases] == ["001", "002", "003", "004", "005"], [case.id for case in cases]
[skill] = (plugins.TASKS / task / "skill").glob("*/SKILL.md")
front = plugins.skill_frontmatter(skill.read_text())
assert FORM.strip() and FORM in skill.read_text(), "FORM is not quoted verbatim from SKILL.md"
assert 30 <= len(front["description"]) <= 200
for case in cases:
    assert front["name"] not in case.prompt.lower(), case.id
    machine = re.findall(r"```|`|[{}\[\]<>=;|\\^~+]|->|^\s*#|^\s*\|.*\|\s*$|^\s*[-*]\s", case.prompt, re.M)
    assert not machine, (case.id, "machine syntax in the prompt", machine)
    verifier = plugins.load_verifier(plugins.TASKS / task / case.verifier)
    for result in right(verifier.EXPECTED):
        verdict = plugins.run_check(verifier, folder(result))
        assert verdict["correct"], (case.id, verdict)
    verdict = plugins.run_check(verifier, folder(wrong(verifier.EXPECTED)))
    assert not verdict["correct"], (case.id, verdict)
    print(case.id, "rejects:", verdict["reason"])
print("ok")
PY
uv run ruff check .
```

Then reread the skill and every prompt against the checklist; the syntax check catches the obvious cases, reading catches the rest (a formula written in words is still a formula).

## 6. Checklist before committing

Every box must hold; step 5 checks the ones code can check.

Task
- [ ] Written to `tasks/<task>/` in the layout above.
- [ ] Exactly 5 use cases that differ in substance (a typical case, edge cases, a tricky rule), not just numbers.

Skill
- [ ] Plain English, general: no data or answers of any use case.
- [ ] States exactly what the final reply must be.
- [ ] States exactly which workspace files must exist (name, columns, order, number format) and which must not change, if that matters.
- [ ] Any tools it brings are general, hold no case data and are described in plain English.

User prompt
- [ ] Plain human language: no code, data syntax, formulas, rule strings, listings, tables, headings or code blocks.
- [ ] Never names the skill; does not restate rules the skill decides.
- [ ] Self-contained: small data in words; attachments as starting files mentioned naturally.
- [ ] One clear request.

Expected output and verifier
- [ ] EXPECTED is computed by a program you trust and checked, never guessed, by a model or by hand.
- [ ] The answer is unique, or the verifier accepts every answer the skill allows.
- [ ] Every use case has its own verifier with EXPECTED and `check(run)`.
- [ ] `check(run)` is deterministic: standard library only, no model, network, clock or randomness.
- [ ] `check(run)` checks only what the skill states; its reason names the first mismatch.
- [ ] No live data.

Validation
- [ ] Each verifier accepts a run built literally from the skill's answer statement and rejects it with one value changed.
- [ ] The prompt syntax check passes; ruff passes.
