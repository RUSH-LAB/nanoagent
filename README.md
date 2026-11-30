# Student plugin benchmark

Benchmarks the plugin tasks students submitted to RUSH with five coding CLI agents (`claude`, `codex`, `hermes`, `pi`, `dsh`) on any model OpenRouter serves. Each plugin's own verifier judges every answer.

| Where | What |
|---|---|
| `benchmark/run.py`, `benchmark/config.yaml` | One run: one task, one harness, one model. |
| `benchmark/sweep.py`, `benchmark/sweep.yaml` | Every task × harness × model, each run its own process, then the summary. |
| `benchmark/summary.py` | Sums every run in `outputs/` up into `outputs/summary.json`. |
| `benchmark/view.py`, `benchmark/viewer/` | `./run.sh view [outputs=<folder>]`: a local page of every run in `outputs/`, live (task / use case × model × harness, the latest run of a cell with a count to pick another), with each run's task (system prompt, prompt, skill), trace, output, check (verifier, EXPECTED beside the output) and efficiency. The page is React with Meta's Astryx design system, built into `benchmark/viewer/dist/` by `install.sh`; a run opens by link (`#run=<folder>&section=trace`). |
| `benchmark/make_cases.py`, `benchmark/make_cases.yaml` | Makes each task's case into `tasks/<plugin>/cases.json`, and checks the existing ones. |
| `benchmark/plugins.py` | Loads a plugin from `tasks/<plugin>/`: its manifest, sandbox, tools and verifier. |
| `benchmark/harnesses.py`, `benchmark/pi-runner/` | Runs a harness: the runners of claude, codex, hermes and dsh, and pi's. |
| `benchmark/profiler.py` | The profile every harness is measured by: model time, tool time, tokens. |
| `tasks/<plugin>/` | Each student's plugin repo, with its `cases.json`: its cases, or the bug that leaves it none. |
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

Runs go to `outputs/<task>/<case>/<model>/<harness>/` (`result.json`, `transcript.json`, `workspace/`), a sweep's logs to `outputs/logs/<task>/<model>/<harness>/run.log`, and the summary to `outputs/summary.json`. Running again skips every case that has a `result.json`.
