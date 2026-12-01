---
name: solve-problem
description: Writes and verifies Python solutions for MBPP programming problems so their official tests pass. Use when asked to solve an MBPP task.
---

# Solve problem

## Task

You are solving one MBPP programming problem. The message gives the task id, the problem statement in plain English, the exact name of the function to write, any setup code, and the official assert tests. Write Python source that defines that function, with any helper functions or imports you need, so that every assert passes.

Solve the problem as stated; do not hard-code the test values. You may use a shell, Python, or other local tools to check your code.

## How the code is judged

- The code is run in a fresh `python -I` process (isolated mode, empty environment, standard library only) with a 10-second limit, in a temporary folder.
- The code is loaded first, followed by the problem's setup code (a newline between them). If loading raises, every test fails.
- Then each official assert runs in that same namespace, in order. Every assert must hold.
- For an assert of the form `assert left == right`, both sides are evaluated and the result must also be made of the same built-in kinds as the expected value: `bool`, `int` and `float` all count as a number; `str`, `bytes`, `list`, `tuple`, `dict`, `set`, `frozenset`, `None` and `complex` must match exactly (a tuple is not a list), checked element by element inside lists, tuples and dicts. Standard-library `collections` types (such as `Counter`, `OrderedDict`, `defaultdict`, a `namedtuple`) count as their built-in base; a class of your own never matches.
- The code must not be empty and must be at most 20000 characters. Do not call `exit()` or end the process.
- Define the function at module level, named exactly as given.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "task_id": <a whole number: the MBPP task id>,
  "code": "<the full Python source of your solution>"
}
```

Its fields:

- `task_id` (whole number): the task id the message gives
- `code` (text): your solution's source, as one JSON string
