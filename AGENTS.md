## Principles

**Zero tolerance for fallbacks.** Never substitute alternate behavior. If the intended path cannot succeed, fail clearly.

**Review every change.** Before finishing a task, review every file you touched and reduce the work to the smallest complete change. Remove unused code, speculative abstractions, and debugging leftovers.

**No LLM as judge.** A plugin's verifier is deterministic code and decides every case. Never use a model to verify a result.

**Keep the layout.** The benchmark's Python is the few files in `benchmark/` (see README.md), with `benchmark/pi-runner/`; each task is its student's repo in `tasks/<plugin>/`, its cases in `tasks/<plugin>/cases.json`. No packages, `src/`, tests or example steps, and no Python at the root.

## Paper

Our paper is `research/paper/`: `paper.tex` holds the preamble and inputs each section from `sections/N_<name>.tex`; citations go in `references.bib`. Every number it states comes from `research/paper/tables/`, which `uv run research/paper/make_tables.py` generates from `tasks/`, `benchmark/` and `outputs/summary.json`; never type a count by hand. A paper we cite or follow has its LaTeX source in `research/raw/<short_name>_<arxiv_id>/`. Build from `research/paper/` with `latexmk -pdf paper.tex`, check the log for errors and undefined citations or references, then `latexmk -c`; `paper.pdf` stays out of git.

## Configuration

All config comes from YAML files (`benchmark/*.yaml`), read with slimconfig, with `key=value` overrides on the command line. Never `argparse`.

## Run

Always run commands from the project root. One environment for the benchmark's Python: declare packages in `pyproject.toml`, and `bash install.sh` sets everything up. Each plugin keeps its own environment, readied by each run in a copy of its folder. Run through `./run.sh`, which loads the secrets in `.env`; no code reads `.env` itself. Check with `uv run ruff check .`.
