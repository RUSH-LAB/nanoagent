## Principles

**Zero tolerance for fallbacks.** Never substitute alternate behavior. If the intended path cannot succeed, fail clearly.

**Review every change.** Before finishing a task, review every file you touched and reduce the work to the smallest complete change. Remove unused code, speculative abstractions, and debugging leftovers.

**No LLM as judge.** A plugin's verifier is deterministic code and decides every case. Never use a model to verify a result.

**Keep the layout.** The benchmark's Python is the few files in `benchmark/` (see README.md), with `benchmark/pi-runner/`; each task is its student's repo in `tasks/<plugin>/`, its cases in `tasks/<plugin>/cases.json` (`tasks/bill-split/` pilots the skill layout in README.md: `plugin/`, `skill/`, `use-cases/`, `verifiers/`, each verifier file defining `EXPECTED` and `def check(workspace)`). A harness gets only a skill, the system prompt `You are a helpful assistant.` and the case's prompt; nothing it is given or that is committed names an absolute machine path. No packages, `src/`, tests or example steps, and no Python at the root.

## Paper

Our paper is `research/paper/`, in ICML 2026 style, and has one section: how the benchmark is run. `paper.tex` holds the preamble and inputs it from `sections/1_method.tex`. Every number it states is a macro in `research/paper/tables/numbers.tex`, which `uv run research/paper/make_tables.py` generates from `tasks/` and `benchmark/`; never type a count by hand. Build from `research/paper/` with `latexmk -pdf paper.tex`, check the log for errors and undefined references, then `latexmk -c`; `paper.pdf` stays out of git.

## Configuration

All config comes from YAML files (`benchmark/*.yaml`), read with slimconfig, with `key=value` overrides on the command line. Never `argparse`.

## Run

Always run commands from the project root. One environment for the benchmark's Python: declare packages in `pyproject.toml`, and `bash install.sh` sets everything up. Each plugin keeps its own environment, readied by each run in a copy of its folder. Run through `./run.sh`, which loads the secrets in `.env`; no code reads `.env` itself. Check with `uv run ruff check .`.
