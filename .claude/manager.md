# Managing this repo

What the `/manager` skill's manager needs to know about this repo, on top of
`AGENTS.md`.

## Pieces

| Part | Where | Done when |
|---|---|---|
| Benchmark | `benchmark/run.py`, `sweep.py`, `summary.py`, `plugins.py`, `harnesses.py`, `profiler.py`, their YAML | `uv run ruff check .`; `./run.sh sweep 'tasks=[bill-split]' 'harnesses=[pi,claude]'` writes correct result.json files and the summary |
| Cases | `benchmark/make_cases.py`, `make_cases.yaml`, `tasks/<plugin>/cases.json` | `./run.sh make_cases 'only=[]'` checks every cases file |
| Setup | `install.sh`, `run.sh`, `pyproject.toml`, `benchmark/pi-runner/` | `rm -rf .venv && bash install.sh` succeeds |

## Review

Reject a piece that adds a fallback, `argparse`, a model as verifier, a
dependency outside `uv`, a folder beyond the layout, code reading `.env`, or an
edit to `tasks/` other than a `cases.json`.
