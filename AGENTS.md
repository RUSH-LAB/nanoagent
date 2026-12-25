## Principles

**Zero tolerance for fallbacks.** Never substitute alternate behavior. If the intended path cannot succeed, fail clearly.

**Review every change.** Before finishing a task, review every file you touched and reduce the work to the smallest complete change. Remove unused code, speculative abstractions, and debugging leftovers.

**No LLM as judge.** A verifier is deterministic code and decides every case. Never use a model to verify a result.

**Every task follows the rule in README.md.**

**Keep the layout.** The benchmark's Python is the few files in `benchmark/`, with `benchmark/pi-runner/`, and one `app.py` a simulated app in `apps/<app>/`, beside its `connector.json` and any licence; what apps share is in `benchmark/apps.py`, and the data warehouses' SQL in `benchmark/sql.py`. No packages, `src/`, tests or example steps, and no Python at the root. A report's script lives beside its report and runs with `uv run`: the paper's, the report template's (`appendix/announcement/report-template/`) and each student's copy of it (`appendix/student-final-submissions/reports/<NetID>/`).

**Leave `appendix/stale/` alone.** It holds the old submissions and the tasks no longer worked on, and their reviews. Never read, search or edit it unless the user asks or a skill names a file in it.

## Paper

Our paper is `research/paper/`, in ICML 2026 style, and has three sections: the background in `sections/1_background.tex`, the benchmark design in `sections/2_method.tex` and the experimental results in `sections/3_results.tex`, followed by an appendix in `sections/4_appendix.tex`. `paper.tex` holds the preamble and inputs all four, the appendix after the bibliography. Every number it states is a macro in `research/paper/tables/numbers.tex`, and every table is a file beside it, which `uv run research/paper/make_tables.py` generates from `submissions/`, `cases/`, `tasks/`, `benchmark/` and the current runs in `outputs/`; never type a count by hand. Build from `research/paper/` with `latexmk -pdf paper.tex`, check the log for errors and undefined references, then `latexmk -c`, which keeps `paper.pdf`: the built `paper.pdf` is committed with every paper change. Todo notes use `\todo` from todonotes and must be removed before submission.

## Configuration

All config comes from YAML files (`benchmark/*.yaml`), read with slimconfig, with `key=value` overrides on the command line. Never `argparse`.

## Run

Always run commands from the project root. One environment for the benchmark's Python: declare packages in `pyproject.toml`, and `bash install.sh` sets everything up. Run through `./run.sh`, which loads the secrets in `.env`; no code reads `.env` itself. Check with `uv run ruff check .`.

## Storage

When the SSD is short of space (check with `df -h /`), put heavy files that git does not track, such as cloned repositories, downloads, datasets and old run outputs, in `/Volumes/OneTouch/nanoagent/`, the external drive. The checkout, its worktrees, `.venv` and `.env` stay on the SSD. If the drive is not mounted, stop and say so. Never touch anything else on the drive.
