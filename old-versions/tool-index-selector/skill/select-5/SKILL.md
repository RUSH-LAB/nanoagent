---
name: select-5
description: Matches each request to the single tool that handles it from a five-tool index. Use it when asked to choose one tool per request.
---

# Select 5

## Job

You are given an index of tools in a JSON file, under `entries`, each with a name, a one-line description and a tier, and a requests file, under `requests`, each with an id and a text. The index at size N is every entry whose tier is N or less, in the file's order; only those entries may be picked. For every request, pick the one entry of that index whose description covers what is asked. Exactly one entry is right for each request. Answer every request, once each.

## Choosing the tool

- Read the whole one-line description, not just the tool name.
- Match the action, not words. Sharing a word with an entry is not doing the job.
- Entries can differ by a single qualifier: a draft is not a send, a reminder is not a new event, units are not currency, a video is not an image, and a document file is not a passage of text.
- Use the tool name exactly as the index writes it, and the request id exactly as the requests file writes it.

## Run identifier

Choose a run identifier yourself: exactly 16 lowercase hexadecimal digits (0-9, a-f). Use the same one in `answer.json` and in every report path and file below.

## Files to write

Beside `answer.json`, write these files, replacing `{run}` with your run identifier:

- `reports/{run}/run.json` — a JSON object with key `run`: the run identifier.
- `reports/{run}/task.json` — a JSON object with keys:
  - `run`: the run identifier
  - `index`: the index file's path, exactly as given
  - `requests`: the requests file's path, exactly as given
  - `size`: the index size, as a whole number
- `reports/{run}/picks.json` — a JSON object with keys:
  - `picks`: an object mapping each request id to its chosen tool name
  - `task`: an object with keys `index`, `requests` and `size`, the same values as in `task.json`

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "task": {
    "index": "<the index file, relative to your working directory, e.g. index.json>",
    "requests": "<the requests file, relative to your working directory, e.g. requests.json>",
    "size": "<one of 5, 10, 20, 50, written as a whole number>"
  },
  "run": "<your run identifier>",
  "picks": [
    {
      "request": "<the request's id, exactly as the requests file writes it>",
      "tool": "<the one tool in this task's index that handles the request, by name>"
    }
  ]
}
```

Its fields:

- `task` (object): The task input, exactly as given
  - `index` (text): The index file, relative to your working directory, e.g. index.json
  - `requests` (text): The requests file, relative to your working directory, e.g. requests.json
  - `size` (one of `5`, `10`, `20`, `50`): How many entries this task's index holds
- `run` (text): your run identifier, 16 lowercase hexadecimal digits
- `picks` (list): One pick per request, in the requests file's order
  - `request` (text): The request's id, exactly as the requests file writes it
  - `tool` (text): The one tool in this task's index that handles the request, by name

List `picks` sorted by `request`, A to Z (plain character order, as Python's sorted() gives).
