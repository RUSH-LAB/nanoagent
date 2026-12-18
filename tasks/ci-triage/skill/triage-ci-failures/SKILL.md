---
name: triage-ci-failures
description: Go through a team's recent CI runs and their job logs to tell which tests are really broken, since when, where and why, and which are just flaky.
---

# Triage a red CI

A team's CI on `main` has been failing for a while and someone wants to know where things stand: which tests are really broken, since which run, on which job and because of what, and which ones only fail now and then. You read the runs and their logs through the CI service's client and work it out.

## The CI client

The CI service is reached through the program `tools/ci.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python`, from the folder that holds the CI session (the `.ci` folder: your workspace):

- `python <skill folder>/tools/ci.py runs` lists the runs on `main`, newest first, one per line: run number, commit (short hash), commit message, author and overall result (`passed` or `failed`). A re-run of a commit is a new run number with the same commit.
- `python <skill folder>/tools/ci.py log <run>` prints the full raw log of that run's `linux` job; add `--job windows` for its `windows` job. Every run has a `linux` job and some also have a `windows` job; the client says so when a run has no such job.

Never open, read, copy or edit anything in `.ci` yourself: it is the CI service's own data.

## What a log holds

Each job's log is the raw log as the CI service keeps it, step by step: the runner's details, the checkout (the commit, `HEAD is now at <hash> <message>`, and the files the commit changed, under `Changed files in this commit:`), setting up Python, installing the dependencies with `pip install -r requirements.txt` (each package collected and downloaded, then one `Successfully installed ...` line with every package and its version), the tests with `pytest -v` (one `PASSED`, `FAILED` or `SKIPPED` line per test, the details of each failure, and pytest's summary), and the exit code. Logs are long, and much of each repeats from run to run.

## The rules

Take the runs in run-number order. For each test, its result on a run is `failed` if any job of that run reports it `FAILED`, `passed` if every job that ran it reports `PASSED`, and it is ignored on runs where it was `SKIPPED` or not run.

1. A test is **flaky** if it both failed and passed on runs of **the same commit** (for example a run and its re-run).
2. A test is **broken** if it is not flaky and it failed on **every** run from its first failure up to and including the newest run, which must be at least 3 runs, and passed on the run before that first failure.
3. **Where it is broken:** `all` if it failed in every job that ran it on those runs; otherwise the one job it failed in (`linux` or `windows`).
4. **The cause** of a broken test is what changed in the run where it first failed, compared with the run before:
   - if that run's install step shows a package at a **different version** from the previous run's, and its commit changed **no file under `src/` or `tests/`**, the cause is that package's version change;
   - otherwise, the cause is that run's **commit**.
5. Every other test (one that never failed, or failed in a pattern none of these rules covers) is left out.

## Output format

Explain briefly what you found, then end your reply with `<answer>` on a line of its own, then one line per broken test, then one line per flaky test, each group in alphabetical order of the test id, then `</answer>` on a line of its own:

```
<answer>
broken | tests/test_export.py::test_csv_header | since run 9 | on windows | cause: pandas 3.0.2 -> 3.1.0
broken | tests/test_invoices.py::test_annual_proration | since run 14 | on all | cause: commit 7f3a9c2
flaky | tests/test_api.py::test_slow_timeout
</answer>
```

- A test id is the path and name exactly as pytest prints it.
- `since run N`: the run where it first failed in its final unbroken streak.
- `on`: `all`, `linux` or `windows`, by rule 3.
- `cause:` either `commit <short hash>`, the commit's short hash as the client lists it, or `<package> <old version> -> <new version>`, the package's name and versions as the install step shows them.
- If nothing is broken or flaky, put the single line `none` between `<answer>` and `</answer>`.
