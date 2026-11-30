# Student plugin benchmark

Benchmarks the plugin tasks students submitted to RUSH with five coding CLI agents (`claude`, `codex`, `hermes`, `pi`, `dsh`) on any model OpenRouter serves. Each plugin's own verifier judges every answer.

| File | What |
|---|---|
| `run.py`, `config.yaml` | The benchmark: every task × model × harness the config names. |
| `make_cases.py`, `make_cases.yaml` | Makes one case per task into `cases/<plugin>.json`, and checks the existing ones. |
| `plugins.py` | Loads a plugin from `tasks/<plugin>/`: its manifest, Python environment, sandbox, tools and verifier. |
| `harnesses.py` | Runs a harness, and the runners of claude, codex, hermes and dsh. |
| `profiler.py` | The profile every harness is measured by: model time, tool time, tokens. |
| `pi-runner/` | pi's runner. |

## Setup (macOS)

```bash
uv sync                                   # add --extra hermes for the hermes harness
(cd pi-runner && npm ci && npm run build)
```

Put `OPENROUTER_API_KEY=...` in `.env`.

## Run

```bash
uv run python run.py                                          # everything config.yaml names
uv run python run.py 'tasks=[bill-split]' 'harnesses=[pi]'    # any field of config.yaml, as key=value
uv run python make_cases.py
```

Runs go to `outputs/<task>/<case>/<model>/<harness>/` (`result.json`, `transcript.json`, `run.log`, `workspace/`), and the summary to `outputs/summary.json`. Running again skips every run that has a `result.json`.
