# Student benchmark

```bash
bash install.sh     # the exact setup: locked harnesses, Node, Python and uv
./run.sh sweep      # every task × harness × model in benchmark/sweep.yaml, 16 at once
./run.sh view       # the dashboard of the finished runs
```

## A task

```
tasks/<plugin>/
  skill/<name>/SKILL.md      how to do the task (and resource files, optional)
  use-cases/NNN.json         exactly 5, one per use case: {"prompt", "verifier"}, maybe "files" and "hosts"
  use-cases/files/NNN/...    the files case NNN's workspace starts with (optional)
  verifiers/verifier_NNN.py  one per case
```

Each student writes one task: one skill and its five use cases. The benchmark only runs tasks; Claude Code writes them with the project skill `.claude/skills/write-task/` (`/write-task <task>`), from the student's submission in `submissions/<plugin>/`. Tasks not yet rewritten by it wait in `old-versions/<plugin>/`, which the runner ignores. `submissions/invalid.json` lists the submissions that are not valid tasks, and why.

- **SKILL.md**: frontmatter `name` and a one-line `description` (30–200 characters); the rules in plain English, and what the skill gives back, said naturally: the reply it writes, or the files it writes and their form, with one canonical form wherever several are possible. It states exactly everything the verifier looks at: what the last reply must be ("reply with only the winner's name", or its closing lines word for word), and which workspace files must exist with what content and format (name, header, row order, number format), and, if the verifier cares, which files must not be changed or created. Never `answer.json`, and no case data or answer values. A skill may bring its own tools: general scripts or programs in its folder (e.g. `scripts/`) that work for any use case, described in plain English in SKILL.md.
- **The prompt**: a real request, written by the student as a user would type it, in plain English with all the case's data. It never names the skill and never mentions `answer.json`.
- **Workspace files** (`"files"`) are copied into the agent's workspace before it starts. A uv project among them is synced offline before the harness starts, off the clock.
- **Network**: none but the model, unless the case lists the hosts it needs (`"hosts"`); only those are reachable.
- **The verifier**: standard-library Python defining only `EXPECTED` and `check(run)`, which returns `{"correct": bool, "reason": str}`. `run` is the run's folder: `run / "workspace"` holds the files the agent left, untouched, `run / "transcript.json"` every entry of the run, its last reply among them, and `run / "raw"` the exact model requests and responses (outside the workspace: the agent never sees its own logs). It checks only what SKILL.md states, for both the reply and the workspace: it accepts exactly that, with only trivial decoration around it (whitespace, Markdown bold, bullets), and never requires anything SKILL.md does not say. It decides every case by code from those, never by a model, and holds task logic only when a case truly has several correct answers. It reads the final reply like this:

```python
import json
from pathlib import Path

EXPECTED = "alice"


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    correct = EXPECTED in replies[-1].lower()
    return {"correct": correct, "reason": f"the reply {'names' if correct else 'does not name'} {EXPECTED}"}
```

## A run

One case, one harness, one model. The harness gets the system prompt `You are a helpful assistant.`, the case's prompt as the user prompt, and its task's skill installed where it reads skills, and runs as a single agent loop (its subagent tools off). When the harness ends without an error, the case's verifier judges the run's folder, after `transcript.json` is written and before `result.json`. Every model call goes through `benchmark/proxy.py`, with one provider, reasoning effort and output limit for all harnesses.

Each run has its own folder in `outputs/`, named by its attributes:
`task-<t>--task-code-hash-<8>--benchmark-version-<v>--case-<NNN>--harness-<h>--harness-version-<v>--model-<m>--started-at-<YYYYMMDDTHHMMSSffffff>`

The task code hash covers `tasks/<t>/`; the benchmark version is `pyproject.toml`'s version; bump it when a change can alter a run's result, which retires the runs of the old version. Only runs of the current task code hash and benchmark version count. A run folder holds:

```
result.json       run, given, result, workspace and efficiency (run.Result)
transcript.json   every entry in time order, typed by run.ENTRY_TYPES, built from raw/
                  (tool_result_modified_by_harness: a tool result the harness changed, e.g. truncated, as it sent it)
workspace/        what the harness wrote
raw/model/        every model request and response as the proxy saw them
raw/<harness>/    the harness's own output and session files, untouched
setup_error.txt   only when setup failed before the harness ran
```

## Reproducible setup

`install.sh` installs everything from lock files: claude, codex and dsh from `benchmark/harnesses-npm/package-lock.json`, pi from `benchmark/pi-runner/package-lock.json`, hermes and the Python packages from `uv.lock`, at the exact Node, Python and uv versions the repo pins. A run fails if its harness reports another version than the one it is named for.
