# Managing this repo

What the `/manager` skill's manager needs to know about this repo, on top of
`AGENTS.md`.

## Pieces

| Part | Where | Done when |
|---|---|---|
| Benchmark | `run.py`, `plugins.py`, `harnesses.py`, `profiler.py`, `config.yaml` | `uv run ruff check .`; `uv run python run.py 'tasks=[bill-split]' 'harnesses=[pi]'` writes a correct result.json and the summary |
| Cases | `make_cases.py`, `make_cases.yaml`, `cases/` | `uv run python make_cases.py 'only=[]'` checks every cases file |
| pi's runner | `pi-runner/` | `npm ci && npm run build` there |

## Review

Reject a piece that adds a fallback, `argparse`, a model as verifier, a
dependency outside `uv`, a folder beyond the flat layout, or an edit to `tasks/`.
