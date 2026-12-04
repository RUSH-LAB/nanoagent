---
name: rewrite-old-task
description: Rewrite one old task from old-versions/<task> and its student submission into a new task in tasks/<task>, following write-task. Use when asked to rewrite or migrate an old task.
---

# Rewrite an old task

The argument is the task name `<task>`. Follow `/write-task` (`.claude/skills/write-task/SKILL.md`) for every rule of the new task; this skill adds only what is specific to migrating our old tasks.

## 1. Read

- `submissions/<task>/`, the student's submission (same name): `nanoagent.yaml` (each task's `description`, `instructions`, `tools` and `reference`: the tool that gives the answer key, or `null` when a tool itself computes it), `contract.py` (input and output types), `src/plugin/` (the code that computes answers), `verifier/` (the student's own checks), `README.md`, any bundled data.
- `old-versions/<task>/`, the old task: its `skill/<name>/SKILL.md`, `use-cases/*.json`, `use-cases/files/`, `verifiers/*.py`. Keep the old skill `<name>`. Write the new task to `tasks/<task>/`; a task already in `tasks/` is rewritten in place.

Stop and report why if `submissions/invalid.json` lists the task, or if no code in the submission computes the answer.

## 2. Compute EXPECTED with the student's code

The student's code is the trusted program of write-task's "The expected output". Run it from a copy outside the repository, with a short script in `/tmp/wt-calc-<task>/`, a folder of this task's own so that parallel rewrites never share one (never in the repository):

```bash
rm -rf /tmp/wt-<task> && cp -R submissions/<task> /tmp/wt-<task> && rm -rf /tmp/wt-<task>/.venv
cd /tmp/wt-<task> && uv sync --frozen --quiet
PYTHONPATH=.:src uv run --frozen python /tmp/wt-calc-<task>/calc.py
```

The script imports the function that computes the answer, found from `nanoagent.yaml` (the `reference` tool or, when `reference` is `null`, the task's tool) into `src/plugin/`: e.g. `from plugin.rules import split` (bill-split), `from plugin.recount import recount_election` (zl166-ranked-choice-recounter), `from plugin.grading import graded` (grade-calculator), `from plugin.standings import Table` (group-stage-standings). It builds each case's input with `contract.py`'s types (or the plugin's own dataclasses) exactly as the prompt states it. When a case starts with files, write them to `/tmp/wt-calc-<task>/<NNN>/`, pass that folder where the code takes a workspace, and copy the same files into `use-cases/files/<NNN>/`. Print each case's result and paste it into EXPECTED unchanged except for writing it in the skill's form. If the code rejects an input, change the case.

## 3. Carry over and drop

Copy from the old task only what the new one uses: skill tools, into `skill/<name>/tools/`, and case files. Give the task its `env/` (`.python-version`, `pyproject.toml`, `uv.lock`), as write-task says. Leave out its old use cases, their sidecars (`use-cases/files/NNN.mtimes.json`, `NNN.env.json`), old verifiers and any `__pycache__/`. The skill and the prompts never mention `answer.json`.

## 4. Validate with this script

This script runs the (code) items of write-task's checklist for our migration, so every migrated task is checked identically. From the project root, set `FORM` to the skill's answer statement, quoted verbatim, and fill in `right` (every valid form an agent may leave for EXPECTED: its first result, reply and workspace, built literally from `FORM`, the rest adding only free text around `<answer> ... </answer>`, or a CSV with spaces and a BOM) and `wrong` (the same with one value changed), then run until it prints `ok`. It also checks that no sidecar is left and that neither the skill nor a prompt mentions `answer.json`.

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
assert not list((plugins.TASKS / task / "use-cases" / "files").glob("*.json")), "a sidecar is left"
assert "answer.json" not in skill.read_text() and not any("answer.json" in case.prompt for case in cases), "answer.json is mentioned"
print("ok")
PY
uv run ruff check .
```

Then reread the skill and every prompt against write-task's checklist; the syntax check catches the obvious cases, reading catches the rest (a formula written in words is still a formula).

## 5. Commit

When it validates, remove the old task in the same commit and commit only the task:

```bash
git rm -r -q old-versions/<task> && git add -A tasks/<task> && git commit -m "<task>: natural skill and 5 use cases"
```

For a task rewritten in place, leave out the `git rm`.
