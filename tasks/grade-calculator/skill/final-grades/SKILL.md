---
name: final-grades
description: Computes final percentages and letter grades from a syllabus and gradebook, with weighted averages and half-up rounding. Use when asked to grade a class.
---

# Final grades

## Inputs you are given

You are given a syllabus file name and a gradebook file name, a run token, a source digest, the syllabus's category weights and letter cutoffs, and, for each student in gradebook order, their exact name, already-computed 6-decimal category percentages, dropped-item identifiers, kept-item counts, and whether they are incomplete.

A student is incomplete when they have no item at all in some category.

## Computing the final percentage

For each complete student:

- For every category, multiply the given 6-decimal percentage by that category's weight.
- Add all those products, then divide by 100.
- Round to exactly 2 decimal places, half up, ties away from zero. Examples: 89.994 becomes 89.99, 89.995 becomes 90.00, 71.255 becomes 71.26.
- Write the result as a string with exactly two decimals, such as "90.00".

Do **not** round or recompute the given category percentages before using them.

## Assigning the letter grade

- Compare the rounded percentage to the syllabus's letter cutoffs.
- Take the highest cutoff the rounded percentage reaches; reaching a cutoff exactly earns that letter.
- Any rounded percentage below the D cutoff gets F.
- Always use the syllabus's cutoffs, not a fixed 90/80/70/60 scale.

## Incomplete students

- An incomplete student gets no percentage and no letter.
- Put only their exact name in the `incomplete` list.

## Files to write

Create a directory `reports/{run}/`, where `{run}` is the exact run token.

### reports/{run}/run.json

A JSON object with one key:

- `"run"`: the run token.

### reports/{run}/scores.json

A JSON object with these keys:

- `"run"`: the run token.
- `"source_sha256"`: the source digest exactly as given.
- `"syllabus"`: the syllabus file name exactly as given.
- `"gradebook"`: the gradebook file name exactly as given.
- `"students"`: an array of student objects, in gradebook order.

Each student object has:

- `"student"`: the exact student name.
- `"incomplete"`: `true` or `false`.
- `"categories"`: an array of category objects, in the order the categories appear in the syllabus.

Each category object has:

- `"name"`: the category name.
- `"percent"`: the given 6-decimal percentage string, or `null` if the student has no item in that category.
- `"dropped"`: the given array of dropped item identifiers; use `[]` if none.
- `"kept"`: the given integer count of kept items.

### reports/{run}/grades.json

A JSON object with these keys:

- `"grades"`: an object with one entry per complete student, in gradebook order.
  - Each key is a complete student's exact name. In the supplied case those names are Ada, Ben, Cleo, Dev, Eve, Fay, Gus, Hana, and Jun; in general, use the names from the gradebook.
  - Each value is an object with:
    - `"percent"`: the computed 2-decimal percentage string.
    - `"letter"`: the letter grade from the syllabus's cutoffs.
- `"incomplete"`: an array of incomplete student names, in gradebook order; use `[]` if none.
- `"task"`: the task input exactly as given, with the syllabus and gradebook file names.

## General rules

- Copy the run token, source digest, file names, student names, category names, percentages, dropped items, and kept counts exactly as provided.
- Preserve gradebook order whenever students are listed.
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
