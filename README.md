# Student plugin benchmark

Benchmarks the plugin tasks students submitted to RUSH with five coding CLI agents (`claude`, `codex`, `hermes`, `pi`, `dsh`) on any model OpenRouter serves. Each plugin's own verifier judges every answer.

| Where | What |
|---|---|
| `benchmark/run.py`, `benchmark/config.yaml` | One run: one task, one harness, one model. |
| `benchmark/sweep.py`, `benchmark/sweep.yaml` | Every task × harness × model, each run its own process, then the summary. |
| `benchmark/summary.py` | Sums every run in `outputs/` up into `outputs/summary.json`. |
| `benchmark/view.py`, `benchmark/viewer/` | `./run.sh view [outputs=<folder>]`: a local page of every run in `outputs/`, live (task / use case × model × harness, the latest run of a cell with a count to pick another), with each run on a full-window page: its task (system prompt, user prompt, skill), trace, output, check (verifier, EXPECTED beside the output) and efficiency, each a collapsible section that stays open or shut across runs. The page is React with Meta's Astryx design system, built into `benchmark/viewer/dist/` by `install.sh`; a run opens by link (`#run=<folder>&section=trace`, `&skill=open` to expand the skill). |
| `benchmark/make_cases.py`, `benchmark/make_cases.yaml` | Makes each task's case into `tasks/<plugin>/cases.json`, and checks the existing ones. |
| `benchmark/plugins.py` | Loads a plugin from `tasks/<plugin>/`: its manifest, sandbox, tools and verifier. |
| `benchmark/harnesses.py`, `benchmark/pi-runner/` | Runs a harness: the runners of claude, codex, hermes and dsh, and pi's. |
| `benchmark/profiler.py` | The profile every harness is measured by: model time, tool time, tokens. |
| `tasks/<plugin>/` | Each student's plugin repo, with its `cases.json`: its cases, or the bug that leaves it none. `tasks/bill-split/` pilots the skill layout (below). |
| `research/paper/` | Our paper on how the benchmark is run (ICML 2026 style), its numbers made by `make_tables.py`. |

## Setup (macOS)

```bash
bash install.sh     # the benchmark's Python environment, pi's runner, the pinned npx harnesses
```

Put `OPENROUTER_API_KEY=...` in `.env`.

## Run

`run.sh` loads `.env`, then runs a script of `benchmark/` with any field of its config as `key=value`. Only a sweep takes lists:

```bash
./run.sh run task=bill-split harness=pi model=deepseek/deepseek-v4-flash-0731   # one run
./run.sh sweep 'tasks=[bill-split]' 'harnesses=[pi,claude]'                    # many, up to max_parallel at once
./run.sh summary
./run.sh make_cases
```

## The task as a skill

Every harness gets the system prompt `You are a helpful assistant.` and the case's prompt. The task is a skill: a `SKILL.md` in plain English, whose only formatted part is the answer, `answer.json` in the current directory. The run installs it in the harness's private home, where the harness reads skills (`skills` in `config.yaml`'s `harness_options`, following [SkillsBench](https://github.com/benchflow-ai/skillsbench)), and records the system prompt, user message and `SKILL.md` in `result.json`.

| Harness | Skill folder | Our system prompt |
|---|---|---|
| claude | `~/.claude/skills/` | replaces Claude Code's (`--system-prompt`) |
| codex | `~/.agents/skills/` | replaces Codex's base instructions (`model_instructions_file`); Codex still adds its developer messages |
| hermes | `~/.hermes/skills/` | replaces only Hermes's identity line (`SOUL.md`); the rest of its prompt stays |
| pi | `~/.pi/agent/skills/` | is the whole prompt, with the skills PI lists (pi-runner) |
| dsh | `~/.agents/skills/` | replaces dsh's identity and persona (`personaPrefix`, no harness identity); its guidance stays |

The skill layout, piloted on `tasks/bill-split/`:

| Path | What |
|---|---|
| `plugin/` | The student's repo, moved unchanged. |
| `skill/<task>/SKILL.md` | The general how-to: the job and every rule, the answer's shape by placeholders, how to decline. No case data. |
| `use-cases/NNN.json` | `{"prompt": ..., "verifier": "verifiers/verifier_NNN.py"}`: the prompt is the whole message the agent gets, with the case's data. |
| `verifiers/verifier_NNN.py` | `EXPECTED` (the reference tool's answer, computed once) and `check(workspace)`, which returns `{"correct": bool, "reason": str}` from the student's verifier. `.venv/bin/python tasks/bill-split/verifiers/verifier_001.py <workspace>` prints it and exits 0 or 1. |

`./run.sh make_cases 'move=[<plugin>]'` moves a task with kept cases there: its source into `plugin/`, the reference answers pinned once, the prompts from each case's data, and the skill's prose written by the model and kept only when code finds no case value, no plugin tool and every answer field in it. Every verifier file must define `EXPECTED` and `def check(workspace)` (`plugins.load_verifier`), checked by `make_cases.py` and by every run. Old-layout tasks keep `cases.json` and get a skill rendered per case; `plugins.py` reads both layouts in one marked place.

Each run gets its own folder, `outputs/<plugin>-<codehash>-<case>-<harness>-<model>-<start>/` (`result.json`, `transcript.json`, `workspace/`), where codehash is `plugins.codehash`, the first 8 hex digits of a SHA-256 over every file of `tasks/<plugin>/`; a sweep's logs go to `outputs/logs/<task>/<model>/<harness>/run.log`, and the summary to `outputs/summary.json`. A run makes only the runs missing for `repeats=N` (default 1) of the same code, case, harness and model.
