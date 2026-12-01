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
  use-cases/NNN.json         one case each: {"prompt", "verifier"}, maybe "files" and "hosts"
  use-cases/files/NNN/...    the files case NNN's workspace starts with (optional)
  verifiers/verifier_NNN.py  one per case
```

A task is made by `make_cases.py` from `submissions/<plugin>/` (the student's code, unchanged) and `cases/<plugin>.json` (its case inputs, removed once the task is made). Neither is read when a task is run or judged. `submissions/invalid.json` lists the submissions that are not valid tasks, and why; they get no task.

- **SKILL.md**: frontmatter `name` and a one-line `description` (30–200 characters); the rules in plain English, then the shape of `answer.json`, with one canonical form wherever several are possible. No case data, answer values, or plugin file, tool or path names.
- **The prompt**: what a real user would type, in plain English with all the case's data. It names the skill and `answer.json`.
- **Workspace files** (`"files"`) are copied into the agent's workspace before it starts. A uv project among them is synced offline before the harness starts, off the clock.
- **Network**: none but the model, unless the case lists the hosts it needs (`"hosts"`); only those are reachable.
- **The verifier**: standard-library Python defining only `EXPECTED` and `check(workspace)`, which returns `{"correct": bool, "reason": str}`. By default the check is exact equality with `EXPECTED`; it holds task logic only when a case truly has several correct answers. Each verifier is proven when made: the student's verifier accepts `EXPECTED`, and `check` accepts it and rejects every copy with one value changed.

## A run

One case, one harness, one model. The harness gets the system prompt `You are a helpful assistant.`, the case's prompt as the user prompt, and the skill installed where it reads skills, and runs as a single agent loop (its subagent tools off). Every model call goes through `benchmark/proxy.py`, with one provider, reasoning effort and output limit for all harnesses.

Each run has its own folder in `outputs/`, named by its attributes:
`task-<t>--task-code-hash-<8>--benchmark-code-hash-<8>--case-<NNN>--harness-<h>--harness-version-<v>--model-<m>--started-at-<YYYYMMDDTHHMMSSffffff>`

The task code hash covers `tasks/<t>/`; the benchmark code hash covers what a run executes (`plugins.RUN_CODE`). Only runs of the current task code hash count, of the current benchmark code hash or one `benchmark/config.yaml` keeps (`kept_benchmark_code_hashes`), for a change no recorded run's path took. A run folder holds:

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
