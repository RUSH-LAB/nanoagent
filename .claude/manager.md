# Managing this repo

What the `/manager` skill's manager needs to know about this repo, on top of
`AGENTS.md`.

## Pieces

| Part | Where | Done when |
|---|---|---|
| taskbench | `benchmark/src/taskbench/`, with tests in `benchmark/test/` | in `benchmark/`: `uv run ruff check .`, `uv run pytest -q` |
| pi's runner | `benchmark/js/pi-runner/` | `npm ci && npm run build && npm test` there |
| Benchmark | `benchmark/examples/benchmark/`, `stepN_` files, config in YAML | its run script `runs/stepN_<name>.sh` succeeds and writes its layout's outputs |

## Review

Reject a piece that adds a fallback, `argparse`, a model as verifier, a
dependency outside `uv`, or an edit to `tasks/` (SHA-pinned data).
