## Principles

**Zero tolerance for fallbacks.** Never substitute alternate behavior. If the intended path cannot succeed, fail clearly.

**Review every change.** Before finishing a task, review every file you touched and reduce the work to the smallest complete change. Remove unused code, speculative abstractions, and debugging leftovers.

**No LLM as judge.** A plugin's verifier is deterministic code and decides every case. Never use a model to verify a result.

**Keep it flat.** A few Python files at the root (see README.md), `pi-runner/`, `cases/` and `tasks/`. No packages, `src/`, tests or example steps.

## Configuration

All config comes from YAML files (`config.yaml`, `make_cases.yaml`), read with slimconfig, with `key=value` overrides on the command line. Never `argparse`.

## Run

Always run commands from the project root. Third-party packages come from `uv`: declare them in `pyproject.toml`, then `uv sync`. Check with `uv run ruff check .`.
