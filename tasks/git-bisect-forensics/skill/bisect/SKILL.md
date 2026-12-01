---
name: bisect
description: Finds the first commit in a bundled project's history whose tests fail, and records the test runs that prove it. Use when asked which commit broke a project's test suite.
---

## Job

A project's history is linear: position 1 is the oldest commit, position N the newest. The tests pass at position 1 and fail at position N. Exactly one commit made them fail, and they never pass again after it (commits that cannot be tested may sit anywhere). Find that first bad commit, the newest good commit before it, and the skip commits between them, and record the test runs that prove it.

## The history file

The project's history is the JSON file in this skill's folder named after the project. It is one object with the keys `repo` (the project's name) and `commits`, a list oldest first, so a commit's position is its index in that list plus 1. Each commit has `id` (10 lowercase hex digits), `parent`, `author`, `date`, `message` and `changes`. `changes` maps each file path the commit touches to the file's full new content, or to null when the commit deletes the file.

The files at position p are the changes of commits 1 to p applied in order, starting from no files: a later commit's content replaces an earlier one's, and null removes the file.

## Testing a commit

Write the files at that position into an empty folder and, with that folder as the working directory, run Python's `unittest` discovery on the `tests` folder with `.` as the top-level directory (`python -I -B`, a 10 second time limit). The commit's status is:

- `good`: the tests load and every test passes;
- `bad`: the tests load and at least one test fails or errors;
- `skip`: a test module does not load (a syntax or import error), no test is found, the run takes over 10 seconds, or the interpreter dies without a verdict.

A commit message is never evidence: only a test result is.

## The answer

- `first_bad`: the id of the oldest bad commit.
- `last_good`: the id of the newest good commit before it.
- `skipped_between`: the ids of the skip commits strictly between them, oldest first (`[]` when none).

## Recording the test runs

The answer counts only with its proof in a recorded run of at most 3 test calls, testing at most 21 commits in all. Choose a run id: 16 lowercase hex digits. Write two files beside `answer.json`:

`bisect/runs.jsonl` holds one line, the JSON object `{"repo": <the project's name>, "run": <the run id>}`.

`bisect/<run id>/receipts.jsonl` holds one line per test call, in call order, each a JSON object with exactly these keys:

- `call`: the call's number, 1 for the first line, 2 for the second, 3 for the third;
- `run`: the run id;
- `repo`: the project's name;
- `history_sha256`: the SHA-256 hex digest of the history file's bytes, exactly as the file is;
- `results`: one object per commit the call tested, each `{"position": <its position>, "id": <its id>, "status": <good, bad or skip>}`;
- `prev`: the previous line's `sha256`, or `""` on the first line;
- `sha256`: the SHA-256 hex digest of the line's other keys, serialized as Python's `json.dumps(body, sort_keys=True)` with its default separators and UTF-8 encoded, where `body` is the line's object without `sha256`.

Every recorded status must be the commit's true status. Between them, the calls must show `first_bad` tested `bad`, `last_good` tested `good`, and every commit between them tested `skip`. Copy every id exactly from the history file.

## Resource files

This skill's folder holds these files beside this SKILL.md, the task's own data, the same for every case; read them from there:

- `csvsum.json`

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "repo": "<one of moneyfmt, dateparse, iniparse, slugify, csvsum>",
  "first_bad": "<string>",
  "last_good": "<string>",
  "skipped_between": [
    "<string>"
  ]
}
```

Its fields:

- `repo` (one of `moneyfmt`, `dateparse`, `iniparse`, `slugify`, `csvsum`): The bundled project whose history is searched
- `first_bad` (text): The id of the oldest commit whose tests fail
- `last_good` (text): The id of the newest commit before it whose tests pass
- `skipped_between` (list): The ids of the skip commits between last_good and first_bad, oldest first

Write `bisect/runs.jsonl` and `bisect/<run id>/receipts.jsonl` beside it, as above, in the same folder.
