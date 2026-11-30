# Student plugin benchmark

Benchmarks the plugin tasks students submitted to RUSH with five coding CLI agents (`claude`, `codex`, `hermes`, `pi`, `dsh`) on any model OpenRouter serves. Each plugin's own verifier judges every answer.

| Where | What |
|---|---|
| `benchmark/run.py`, `benchmark/config.yaml` | One run: one task, one harness, one model. |
| `benchmark/sweep.py`, `benchmark/sweep.yaml` | Every task × harness × model, each run its own process, then the summary. |
| `benchmark/summary.py` | Sums every run in `outputs/` up into `outputs/summary.json`. |
| `benchmark/view.py`, `benchmark/viewer/` | `./run.sh view`: a local page of every run in `outputs/`, live (task case × model × harness), with each run's task, trace, output, check and efficiency. The page is React with Meta's Astryx design system, built into `benchmark/viewer/dist/` by `install.sh`; a run opens by link (`#run=<folder>&section=trace`). |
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

Every harness gets the system prompt `You are a helpful assistant.` and one user message, `Use the <task> skill to complete the task.` The case is a skill (`plugins.render_skill`): a `SKILL.md` in plain English (the job, its background and rules, its input), whose only formatted part is the answer, `answer.json` in the current directory. The run installs it in the harness's private home, where the harness reads skills (`skills` in `config.yaml`'s `harness_options`, following [SkillsBench](https://github.com/benchflow-ai/skillsbench)), and records the system prompt, user message and `SKILL.md` in `result.json`.

| Harness | Skill folder | Our system prompt |
|---|---|---|
| claude | `~/.claude/skills/` | replaces Claude Code's (`--system-prompt`) |
| codex | `~/.agents/skills/` | replaces Codex's base instructions (`model_instructions_file`); Codex still adds its developer messages |
| hermes | `~/.hermes/skills/` | replaces only Hermes's identity line (`SOUL.md`); the rest of its prompt stays |
| pi | `~/.pi/agent/skills/` | is the whole prompt, with the skills PI lists (pi-runner) |
| dsh | `~/.agents/skills/` | replaces dsh's identity and persona (`personaPrefix`, no harness identity); its guidance stays |

The skill layout, piloted on `tasks/bill-split/`: `plugin/` (the student's repo, moved unchanged), `use-cases/<case>.json` (one case each), `skill/<task>/SKILL.md` (made by `make_cases.py` from the first case) and `verify.py` (`.venv/bin/python tasks/bill-split/verify.py <workspace>`: right or wrong, by the same check a run uses). `plugins.py` reads both layouts in one marked place.

Runs go to `outputs/<task>/<case>/<model>/<harness>/` (`result.json`, `transcript.json`, `workspace/`), a sweep's logs to `outputs/logs/<task>/<model>/<harness>/run.log`, and the summary to `outputs/summary.json`. Running again skips every case that has a `result.json`.
