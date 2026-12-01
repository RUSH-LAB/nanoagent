---
name: solve-problem
description: Finds and submits the exact reference solution for an MBPP task, verifying it against the existing test run. Use it when asked to provide a passing Python solution.
---

# Solve problem

## Job

You are given a coding task identifier and must return the exact Python source that already passes the task's assertions. The authoritative source is stored in the local task data and must be submitted unchanged.

## Data files

- `mbpp_test.json` — JSON array adjacent to this file. Each record contains:
  - a whole-number task identifier;
  - the problem statement;
  - the name of the function to define;
  - any setup code;
  - the list of assertion statements that must pass;
  - the reference Python source, stored as a JSON-encoded string. Parsing the record gives the decoded source text.
- `runs/<task_id>/<code_sha256>.json` — one run record per executed test run. Each is a JSON object with exactly these keys: `task_id`, `code_sha256`, `tests_sha256`, `load_error`, `passed`, `total`, `all_passed`, and `results`. `results` is an array of objects, each with `test`, `passed`, and `error`.

## Procedure

1. Read the task identifier from your instructions.
2. Open `mbpp_test.json`, find the record whose task identifier matches.
3. Take the decoded reference source from that record. Use every character exactly, including indentation and trailing whitespace.
4. Compute the SHA-256 digest of the decoded source as UTF-8 without adding a newline.
5. Form the run record path with that task identifier and digest, and open it.
6. Confirm the run record's task identifier matches, its `code_sha256` matches your digest, and its `all_passed` is `true`.
7. Submit that task identifier and that exact decoded source. Do not modify or re-encode it.

## Rules

- Never reformat, reindent, or "fix" the reference source.
- Never hard-code assertion values; the reference source is the solution.
- Do not create, edit, or delete any files.
- Do not call external test services; the run record is the required evidence.
- You may use a shell, Python, or any local tools to parse the files and compute hashes.

## Resource files

This skill's folder holds these files beside this SKILL.md, the task's own data, the same for every case; read them from there:

- `mbpp_test.json`

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "task_id": <a whole number: integer>,
  "code": "<string>"
}
```

Its fields:

- `task_id` (whole number)
- `code` (text)
