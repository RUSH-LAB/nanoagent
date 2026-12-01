---
name: impose-booklet
description: Assigns page IDs to the front and back slots of a folded booklet printing plan. Use it when asked to lay out booklet sheets.
---

# Impose booklet

## Job

You are given the run token, the original task object, the padded pages list, and the sheet count. Build the booklet printing plan by assigning each padded page ID to a slot on a sheet, then write the two workspace files described below. You may use a shell, Python, or any local tools you like to compute and write the files.

## Given values

- The run token is given to you. Use it, exactly as given, wherever the run value is required and as `<token>` in both workspace file names.
- The original task object is `{"pages": [...]}` holding the ordered page IDs list exactly as given: 0 to 32 unique, nonempty IDs, each at most 40 characters; `__BLANK__` is reserved.
- The padded pages list is the original page IDs with `__BLANK__` entries appended so its length is a multiple of four.
- The sheet count is the number of sheets to build; an empty document has no sheets.

## Build the sheets

- Make a working copy of the padded pages list.
- Number sheets starting at 1, outside sheet first.
- For sheet 1, then sheet 2, and so on up to the sheet count, place and remove IDs as follows:
  1. Put the last remaining ID in the front-left slot.
  2. Put the first remaining ID in the front-right slot.
  3. Put the first remaining ID in the back-left slot.
  4. Put the last remaining ID in the back-right slot.
- Remove each ID from the working copy as soon as it is placed.
- If there are no pages, build no sheets; the sheets list is `[]`.

## Conventions

- This is one fixed left-bound booklet convention; it is a logical plan, not a printer-driver setting.
- Do not fill sheets in reading order, sort IDs, swap sides, rotate anything, drop `__BLANK__` entries, or move them elsewhere. Repeated `__BLANK__` entries are intentional.
- Copy every page ID exactly, including capitalization, leading and trailing spaces, and Unicode.
- Do not modify the run token or the original task object.

## Workspace files

Beside the answer file, write exactly two JSON files.

1. `booklets/<token>.read.json`

   JSON object with these keys:
   - `run`: the run token
   - `task`: the original task object, containing:
     - `pages`: the ordered page IDs list
   - `padded_pages`: the padded pages list, in the given order
   - `sheet_count`: the sheet count

2. `booklets/<token>.json`

   Exactly the same JSON object as `answer.json`. Its keys are:
   - `run`: the run token
   - `task`: the original task object, containing:
     - `pages`: the ordered page IDs list
   - `sheets`: the list of built sheets. Each sheet object has:
     - `sheet`: whole-number sheet number, starting at 1
     - `front_left`: page ID for the front-left slot, or `__BLANK__`
     - `front_right`: page ID for the front-right slot, or `__BLANK__`
     - `back_left`: page ID for the back-left slot, or `__BLANK__`
     - `back_right`: page ID for the back-right slot, or `__BLANK__`

No other files are required. Keep any reasoning brief.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run": "<the run token, as given>",
  "task": {
    "pages": [
      "<string>"
    ]
  },
  "sheets": [
    {
      "sheet": <a whole number: sheet number, starting at 1, outside sheet first>,
      "front_left": "<page ID printed on the front, left side, or __BLANK__>",
      "front_right": "<page ID printed on the front, right side, or __BLANK__>",
      "back_left": "<page ID printed on the back, left side, or __BLANK__>",
      "back_right": "<page ID printed on the back, right side, or __BLANK__>"
    }
  ]
}
```

Its fields:

- `run` (text): The run token, as given
- `task` (object): Original task input
  - `pages` (list): 0 to 32 unique nonempty page IDs in reading order, at most 40 characters each; __BLANK__ is reserved
- `sheets` (list): The printing plan saved as JSON
  - `sheet` (whole number): Sheet number, starting at 1, outside sheet first
  - `front_left` (text): Page ID printed on the front, left side, or __BLANK__
  - `front_right` (text): Page ID printed on the front, right side, or __BLANK__
  - `back_left` (text): Page ID printed on the back, left side, or __BLANK__
  - `back_right` (text): Page ID printed on the back, right side, or __BLANK__
