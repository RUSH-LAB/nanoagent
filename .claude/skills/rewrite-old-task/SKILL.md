---
name: rewrite-old-task
description: Rewrite one old task from old-versions/<task> and its student submission into a new task in tasks/<task>, following write-task. Use when asked to rewrite or migrate an old task.
---

# Rewrite an old task

The argument is the task name `<task>`. Follow `/write-task` (`.claude/skills/write-task/SKILL.md`) for every rule of the new task; this skill adds only what is specific to migrating our old tasks.

## 1. Read

- `submissions/<task>/`, the student's submission (same name): `nanoagent.yaml` (each task's `description`, `instructions`, `tools` and `reference`: the tool that gives the answer key, or `null` when a tool itself computes it), `contract.py` (input and output types), `src/plugin/` (the code that computes answers), `verifier/` (the student's own checks), `README.md`, any bundled data.
- `old-versions/<task>/`, the old task: its `skill/<name>/SKILL.md`, `use-cases/*.json`, `use-cases/files/`, `verifiers/*.py`. Keep the old skill `<name>`. Write the new task to `tasks/<task>/`; a task already in `tasks/` is rewritten in place.

Stop if `submissions/invalid.json` lists the task. If the job is not a task for a reason in write-task's section 2a, add it to `submissions/invalid.json` with that category and stop.

## 2. Compute EXPECTED with the student's code

The student's code is the solver of write-task's verifiers. Find the function that computes the answer from `nanoagent.yaml` (the `reference` tool or, when `reference` is `null`, the task's tool) in `src/plugin/`: e.g. `plugin.rules.split` (bill-split), `plugin.recount.recount_election` (zl166-ranked-choice-recounter), `plugin.grading.graded` (grade-calculator), `plugin.standings.Table` (group-stage-standings). Copy it, with the submission's modules it imports (`contract.py` among them when it needs its types), into `tasks/<task>/verifiers/`, unchanged except for its imports and what `uv run ruff check .` reports, and add any package it needs to the task's `env/pyproject.toml`. Each verifier builds its case's input with `contract.py`'s types (or the plugin's own dataclasses) exactly as the prompt states it, its starting files read from `use-cases/files/<NNN>/`, calls that code and sets EXPECTED to the result written in the skill's form. If the code rejects an input, change the case. The student's input types are the solver's, not the person's: a case's starting files are what the person actually has, in the form they have it (write-task's "The situation is real"), and the verifier turns them into the solver's input. The old task's prompts and files are no model for this; many fail the real-chat test.

## 3. Carry over and drop

Copy from the old task only what the new one uses: skill tools, into `skill/<name>/tools/`, and case files. Give the task its `env/` (`.python-version`, `pyproject.toml`, `uv.lock`), as write-task says. Leave out its old use cases, their sidecars (`use-cases/files/NNN.mtimes.json`, `NNN.env.json`), old verifiers and any `__pycache__/`. The skill and the prompts never mention `answer.json`.

## 4. Validate

Run `./run.sh check task=<task>` until it passes. It checks the (code) items of write-task's checklist, so every migrated task is checked alike; its layout check also finds any sidecar left, and it fails if the skill or a prompt mentions `answer.json`.

Then reread the skill and every prompt against write-task's checklist; the syntax check catches the obvious cases, reading catches the rest (a formula written in words is still a formula).

## 5. Commit

When it validates, remove the old task in the same commit and commit only the task:

```bash
git rm -r -q old-versions/<task> && git add -A tasks/<task> && git commit -m "<task>: natural skill and 5 use cases"
```

For a task rewritten in place, leave out the `git rm`.
