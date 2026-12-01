---
name: final-grades
description: Computes final percentages and letter grades from a syllabus and gradebook, with weighted averages and half-up rounding. Use when asked to grade a class.
---

# Final grades

## Inputs you are given

You are given the path of a syllabus file and of a gradebook file in your working directory, a run token and a combined source digest.

The syllabus is a JSON object with the course, its `categories` (each with a `name`, a `weight` in percentage points, the weights totaling 100, and `drop_lowest`, how many of its lowest items to drop), `late_points_per_day`, `late_points_max`, and `cutoffs` for A, B, C and D. The gradebook is a JSON object whose `students` list gives, for each student in order, their `student` name and their `items`, each with a `category`, a `name`, `earned`, `possible` and `days_late`.

## Item and category percentages

Work in exact arithmetic (fractions or decimals), never binary floating point.

- An item's percentage is 100 × earned ÷ possible. An item whose `earned` is null or missing counts as 0 earned.
- A late item (`days_late` above 0) then loses `late_points_per_day` × `days_late` percentage points, but never more than `late_points_max`.
- An item's percentage never goes below 0: a penalty that would take it below 0 leaves it at 0.
- In each category, drop the student's `drop_lowest` lowest-percentage items, but always keep at least one item: with n items, drop min(`drop_lowest`, n − 1). Ties in percentage are broken by item name, the smaller name in plain character order dropped first.
- The category percentage is the mean of the kept items' percentages, cut toward zero (truncated, never rounded) to exactly 6 decimals, written as a string such as "83.333333".
- A student with no item at all in some category is incomplete. That category's percentage is null, with no dropped items and 0 kept.

## Computing the final percentage

For each complete student:

- For every category, multiply its 6-decimal percentage by that category's weight.
- Add all those products, then divide by 100.
- Round to exactly 2 decimal places, half up, ties away from zero. Examples: 89.994 becomes 89.99, 89.995 becomes 90.00, 71.255 becomes 71.26.
- Write the result as a string with exactly two decimals, such as "90.00".

## Assigning the letter grade

- Compare the rounded percentage to the syllabus's letter cutoffs.
- Take the highest cutoff the rounded percentage reaches; reaching a cutoff exactly earns that letter.
- Any rounded percentage below the D cutoff gets F.
- Always use the syllabus's cutoffs, not a fixed 90/80/70/60 scale.

## Incomplete students

- An incomplete student gets no percentage and no letter.
- Put only their exact name in the `incomplete` list.

## Files to write

Create a directory `reports/{run}/`, where `{run}` is the run token.

### reports/{run}/run.json

A JSON object with one key:

- `"run"`: the run token.

### reports/{run}/scores.json

A JSON object with these keys:

- `"run"`: the run token.
- `"source_sha256"`: the combined source digest exactly as given (the sha256 hex of the text `<syllabus file's sha256 hex>:<gradebook file's sha256 hex>`).
- `"syllabus"`: the syllabus path exactly as given.
- `"gradebook"`: the gradebook path exactly as given.
- `"students"`: an array of student objects, in gradebook order.

Each student object has:

- `"student"`: the exact student name.
- `"incomplete"`: `true` or `false`.
- `"categories"`: an array of category objects, in the order the categories appear in the syllabus.

Each category object has:

- `"name"`: the category name.
- `"percent"`: the 6-decimal category percentage string, or `null` if the student has no item in that category.
- `"dropped"`: the names of the dropped items, sorted; `[]` if none.
- `"kept"`: the integer count of kept items.

### reports/{run}/grades.json

A JSON object with these keys:

- `"grades"`: an object with one entry per complete student, in gradebook order. Each key is the student's exact name; each value is an object with:
  - `"percent"`: the computed 2-decimal percentage string.
  - `"letter"`: the letter grade from the syllabus's cutoffs.
- `"incomplete"`: an array of incomplete student names, in gradebook order; use `[]` if none.
- `"task"`: an object with `"syllabus"` and `"gradebook"`, the two paths exactly as given.

## General rules

- Copy the run token, source digest, paths and student names exactly as given.
- The grades in `answer.json` and in `grades.json` must be the same.
- Complete students appear only in `grades`; incomplete students appear only in `incomplete`.
- You may use a shell or Python to do the calculations and write the files.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "task": {
    "syllabus": "<string>",
    "gradebook": "<the gradebook file, relative to your working directory, e.g. inputs/gradebook.json>"
  },
  "run": "<string>",
  "grades": [
    {
      "student": "<the student's name, exactly as the gradebook writes it>",
      "percent": "<string>",
      "letter": "<one of A, B, C, D, F>"
    }
  ],
  "incomplete": [
    "<string>"
  ]
}
```

Its fields:

- `task` (object): The task input, exactly as given
  - `syllabus` (text)
  - `gradebook` (text): The gradebook file, relative to your working directory, e.g. inputs/gradebook.json
- `run` (text)
- `grades` (list): One grade per complete student, in the gradebook's order; [] for none
  - `student` (text): The student's name, exactly as the gradebook writes it
  - `percent` (text)
  - `letter` (one of `A`, `B`, `C`, `D`, `F`): The letter the rounded percentage earns under the syllabus's cutoffs
- `incomplete` (list): Every student a category has no item for, in the gradebook's order; [] for none

List `grades` sorted by `student`, A to Z (plain character order, as Python's sorted() gives).
