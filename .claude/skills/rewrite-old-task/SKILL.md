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

The student's code is the trusted program of write-task's "Expected outputs". Run it from a copy outside the repository, with a short script in `/tmp/wt-calc/` (never in the repository):

```bash
rm -rf /tmp/wt-<task> && cp -R submissions/<task> /tmp/wt-<task> && rm -rf /tmp/wt-<task>/.venv
cd /tmp/wt-<task> && uv sync --frozen --quiet
PYTHONPATH=.:src uv run --frozen python /tmp/wt-calc/<task>.py
```

The script imports the function that computes the answer, found from `nanoagent.yaml` (the `reference` tool or, when `reference` is `null`, the task's tool) into `src/plugin/`: e.g. `from plugin.rules import split` (bill-split), `from plugin.recount import recount_election` (zl166-ranked-choice-recounter), `from plugin.grading import graded` (grade-calculator), `from plugin.standings import Table` (group-stage-standings). It builds each case's input with `contract.py`'s types (or the plugin's own dataclasses) exactly as the prompt states it. When a case starts with files, write them to `/tmp/wt-calc/<NNN>/`, pass that folder where the code takes a workspace, and copy the same files into `use-cases/files/<NNN>/`. Print each case's result and paste it into EXPECTED unchanged except for writing it in the skill's form. If the code rejects an input, change the case.

## 3. Carry over and drop

Copy from the old task only what the new one uses: skill resources and case files. Leave out its old use cases, their sidecars (`use-cases/files/NNN.mtimes.json`, `NNN.env.json`), old verifiers and any `__pycache__/`. The skill and the prompts never mention `answer.json`. After write-task's validation, also check that no sidecar is left: `ls tasks/<task>/use-cases/files/*.json` must find nothing.

## 4. Commit

When it validates, remove the old task in the same commit and commit only the task:

```bash
git rm -r -q old-versions/<task> && git add -A tasks/<task> && git commit -m "<task>: natural skill and 5 use cases"
```

For a task rewritten in place, leave out the `git rm`.
