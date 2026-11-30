## Principles

**Zero tolerance for fallbacks.** Never substitute alternate behavior. If the intended path cannot succeed, fail clearly.

**Review every change.** Before finishing a task, review every file you touched and reduce the work to the smallest complete change. Remove unused code, speculative abstractions, and debugging leftovers.

**No LLM as judge.** A plugin's verifier is deterministic code and decides every case. Never use a model to verify a result.

This repo only benchmarks the plugin tasks in `tasks/` with the coding CLI agents `claude`, `codex`, `hermes`, `pi` and `dsh`. See README.md.

## Configuration

- All config comes from YAML files and never uses `argparse`.
- Reuse an existing config when its structure fits. Don't copy it.

## The benchmark example

`benchmark/examples/benchmark/` is split into numbered steps. Every file for step N starts with `stepN`:

| What | Location |
|---|---|
| Script | `stepN_<name>.py` |
| Config | `configs/stepN_<name>.yaml` |
| Run script | `runs/stepN_<name>.sh` |
| Outputs (git-ignored) | `outputs/stepN_<name>/` |

Every run script moves to `benchmark/` and runs the step with `.venv/bin/python`, its config (`config=`) and its output folder (`home=`). Overrides go after `--`. A step's run folder is typed: its `Run` declares `layout: <class>` (a slimconfig `Layout`), and slimconfig fails the run on anything in the folder the layout does not declare.

## Run

Always run commands from the project root. Third-party packages come from `uv`. Declare them under `dependencies` in `benchmark/pyproject.toml`, then `uv sync --extra dev` in `benchmark/`. Checks: `uv run ruff check .` and `uv run pytest -q` in `benchmark/`.
