# Managing this repo

What the `/manager` skill's manager (`nanoagent/manager`) needs to know about
this repo, on top of `AGENTS.md` and `README.md`. The working branch is
`student-benchmark`; `production` is the default branch and is never pushed to.
Workers branch from `origin/student-benchmark`, symlink the main checkout's
`.env` into their worktree (never commit it), and run everything through
`./run.sh`.

## Pieces

| Piece | Where | Done when |
|---|---|---|
| Benchmark | `benchmark/*.py`, `benchmark/*.yaml`, `benchmark/pi-runner/`, `benchmark/viewer/` | `uv run ruff check .`; `./run.sh check task=<t>` passes on every task; a small sweep of one task writes correct `result.json` files; `pyproject.toml`'s version bumped if a run's result can change |
| Task | `tasks/<task>/` only, written by the `write-task` skill (or `rewrite-old-task` from `old-versions/` and `submissions/`) | `./run.sh check task=<t>`; a pilot `./run.sh sweep 'tasks=[<t>]' max_parallel=4` with every wrong or error run read and each one the agent's own mistake |
| Setup | `install.sh`, `run.sh`, `pyproject.toml`, `uv.lock` | `rm -rf .venv && bash install.sh` succeeds |
| Paper | `research/paper/`, only when the user asks for that edit | `latexmk -pdf paper.tex` in `research/paper/` with no errors or undefined references, then `latexmk -c`; `paper.pdf` committed with the change; numbers only from `uv run research/paper/make_tables.py` |

Two pieces that edit the same files are one piece. A benchmark change that a
task needs is its own piece, and the task depends on it.

## Credit

Every sweep shares one OpenRouter key. OpenRouter holds back up to about
$1.16 for each model call in flight, and `sweep.py` refuses to start when the
account cannot cover one call per run going at once. Keep pilots at
`max_parallel=4` while a full sweep runs, and check the balance
(`/api/v1/credits`, not only `/api/v1/key`) before starting several sweeps.

## Review

Reject a piece that:

- adds a fallback, a silent retry, `argparse`, a model as verifier, a dependency
  outside `uv`, Python outside `benchmark/`, or code reading `.env`;
- weakens the sandbox: a run sees nothing outside its own folders, with no
  `/tmp` and no system temp;
- in a task, holds a typed-in expected answer (verifiers compute `EXPECTED`
  with solver code in `verifiers/`, from the case's original input in
  `tasks/<task>/use-cases/`, holding only facts the input cannot give);
- in a task, has a degenerate case (a plausible mistake reaches the expected
  answer), makes a case hard by ambiguity, trick wording or format traps, or
  reads the answer from anything but the last `<answer> ... </answer>` block
  of the final reply and the files the skill names;
- edits `research/paper/` without the user asking, or types a number into it.

## Done

Merge accepted branches into `student-benchmark` one at a time, rerun the
piece's checks after each, and push `student-benchmark` (never force-push).
After a change that alters results, the runs of the old version no longer
count: clear them from `outputs/` and run `./run.sh sweep`. Read every wrong
or error run, fix causes on our side at the root, and report results per task
and per harness.
