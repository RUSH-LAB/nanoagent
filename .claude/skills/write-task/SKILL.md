---
name: write-task
description: Rewrite or create one benchmark task in tasks/<task>/ (its skill and 5 natural use cases with code-computed verifiers) from the student's submission. Use when asked to write, rewrite or fix a task.
---

# Write a task

The argument is the task name `<task>`. Its submission is `submissions/<task>/` (same name). Follow README.md's "A task" rule exactly; it wins over anything here.

## 1. Read

- README.md, section "A task".
- `submissions/<task>/`: `nanoagent.yaml` (each task's `description`, `instructions`, `tools` and `reference`: the tool that gives the answer key, or `null` when a tool itself computes it), `contract.py` (input and output types), `src/plugin/` (the code that computes answers), `verifier/` (the student's own checks), `README.md`, any bundled data.
- `old-versions/<task>/`: the old task, not yet rewritten: its `skill/<name>/SKILL.md`, `use-cases/*.json`, `use-cases/files/`, `verifiers/*.py`. Write the new task to `tasks/<task>/`; a task already in `tasks/` is rewritten in place.

If `submissions/invalid.json` lists the task, or no code in the submission computes the answer, stop and report why.

## 2. SKILL.md

Write `tasks/<task>/skill/<name>/SKILL.md` (keep the old `<name>`) as a person would write instructions for this job:

- Frontmatter: exactly `name` and a one-line `description` of 30 to 200 characters.
- The steps and every rule the student's code applies (rounding, ties, order, edge cases), in plain English.
- The form of the result, with one canonical form wherever several are possible: a file a person would ask for (e.g. `standings.csv` with this exact header, `occurrences.txt` with one per line), or a reply that ends with fixed lines a verifier can read (e.g. `Name: $12.34` per person, then `Total: $12.34`; or `Winner: name`).
- State exactly everything the verifier looks at, since it checks that and nothing else: what the last reply must be ("reply with only the winner's name", or "end your reply with exactly these lines: ..."), and which workspace files must exist with what content and format (name, header, row order, number format), and, if the verifier cares, which files must not be changed or created.
- Never `answer.json`, no data or answer of any use case.
- The skill may bring its own tools: general scripts or programs in `tasks/<task>/skill/<name>/` (e.g. `scripts/`) that work for any use case of the task and hold no use-case data or answers, described in plain English in SKILL.md.

## 3. Use cases

Write exactly 5: `tasks/<task>/use-cases/001.json` … `005.json`, each `{"prompt": ..., "verifier": "verifiers/verifier_NNN.py"}`, plus `"files": {"<workspace path>": "use-cases/files/NNN/<file>"}` when the workspace starts with files (store them under `use-cases/files/NNN/`) and `"hosts": [...]` only if the run needs the internet.

- Each prompt reads like a real person typing a request: varied phrasing, length and detail across the five (a terse one-liner, a chatty paragraph, a forwarded message, a file to open, ...). All the case's data is inline or in the starting files; use starting files in at least one case when the job naturally comes with files.
- A prompt is plain human language only: no code, no JSON, CSV, YAML or other machine syntax, no formulas or rule strings (RRULE text, ballot notation like `a>b`), no file listings, no Markdown tables, headings or code blocks. Small data is told in words as a person would say it ("Priya and Tom shared a margherita pizza for $18"); anything a real user would attach as a file goes into a starting file, and the prompt just mentions it naturally ("the gradebook is in this folder").
- Never name the skill, never mention `answer.json`. Ask for the result as a person would ("who won?", "save it as standings.csv"), matching SKILL.md's form.
- The five differ in substance: a typical case, edge cases (empty result, zero, tie, boundary) and at least one case where a tricky rule decides the answer. Not just different numbers. The same data under two different rules (e.g. two rulesets) is a good pair.
- A prompt never spells out a rule SKILL.md gives (the tie-break, the rounding): the skill must decide it. Hinting at the situation ("I think there's a tie") is fine.

## 4. Compute EXPECTED with the student's code

Never work out an answer yourself or with a model. Run the submission's own code on each case's input, from a copy outside the repository and a short script in `/tmp/wt-calc/` (never in the repository):

```bash
rm -rf /tmp/wt-<task> && cp -R submissions/<task> /tmp/wt-<task> && rm -rf /tmp/wt-<task>/.venv
cd /tmp/wt-<task> && uv sync --frozen --quiet
PYTHONPATH=.:src uv run --frozen python /tmp/wt-calc/<task>.py
```

The script imports the function that computes the answer, found from `nanoagent.yaml` (the `reference` tool or, when `reference` is `null`, the task's tool) into `src/plugin/`: e.g. `from plugin.rules import split` (bill-split), `from plugin.recount import recount_election` (zl166-ranked-choice-recounter), `from plugin.grading import graded` (grade-calculator), `from plugin.standings import Table` (group-stage-standings). It builds each case's input with `contract.py`'s types (or the plugin's own dataclasses) exactly as the prompt states it. When a case starts with files, write them to `/tmp/wt-calc/<NNN>/`, pass that folder where the code takes a workspace, and copy the same files into `use-cases/files/<NNN>/`. Print each case's result and paste it into EXPECTED unchanged except for writing it in SKILL.md's form. If the code rejects an input, change the case. If no code computes the answer, stop and report it.

## 5. Verifiers

Write `tasks/<task>/verifiers/verifier_001.py` … `005.py`: standard-library Python holding only a docstring, imports, one `EXPECTED = ...` and `def check(run):` (optionally an `if __name__ == "__main__":` guard), returning `{"correct": bool, "reason": str}`. Generate the five from one template so they differ only in EXPECTED.

- A file result: read `Path(run) / "workspace" / "<file>"`. A reply: the last entry of `json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]` with `"type": "assistant_message"`, its `"content"` (README.md shows it).
- Parse strictly and deterministically, then compare to EXPECTED; the reason says what differed.
- The verifier is coupled to SKILL.md: it checks only what SKILL.md states, for both the reply and the workspace, accepts exactly that, and never requires anything SKILL.md does not say. Accept that form with only trivial decoration and nothing else: in a reply, the closing lines SKILL.md states, at its end and in its order, with optional bullets, bold (`**Total:** $12.34`), backticks and code-fence lines around them; in a CSV, the exact header and rows, whitespace around cells, a BOM and blank lines ignored; row order only where SKILL.md fixes it.
- No model, no network, nothing outside the run folder (a skill resource only as `Path(__file__).parents[1] / "skill" / ...`).

## 6. Validate

From the project root, set `FORM` to SKILL.md's answer statement, quoted verbatim (the text that states the last reply and the workspace files), and fill in `right` (every valid form an agent may leave for EXPECTED: its first result, reply and workspace, is built literally from `FORM`, the rest add only trivial decoration, e.g. Markdown bullets and bold, a CSV with spaces and a BOM) and `wrong` (the same with one value changed), then run until it prints `ok`:

```bash
uv run python - <task> <<'PY'
import json, re, sys, tempfile
from pathlib import Path
sys.path.insert(0, "benchmark")
import plugins


FORM = """..."""  # SKILL.md's answer-form text, verbatim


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
assert 30 <= len(front["description"]) <= 200 and "answer.json" not in skill.read_text()
assert not list((plugins.TASKS / task / "use-cases").glob("files/*.json")), "an old case's sidecar is left"
for case in cases:
    assert "answer.json" not in case.prompt and front["name"] not in case.prompt.lower(), case.id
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

Then reread SKILL.md and every prompt against README.md's rule and steps 2 and 3; the machine-syntax check catches the obvious cases, and reading catches the rest (a formula written in words is still a formula).

## 7. Commit

Copy from the old task only what the new one uses (skill resources, case files); leave out its old use cases, their sidecars (`use-cases/files/NNN.mtimes.json`, `NNN.env.json`, which run.py reads), old verifiers and any `__pycache__/`. When it validates, remove the old task in the same commit and commit only the task: `git rm -r -q old-versions/<task> && git add -A tasks/<task> && git commit -m "<task>: natural skill and 5 use cases"` (for a task rewritten in place, leave out the `git rm`).
