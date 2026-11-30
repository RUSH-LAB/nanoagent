---
name: audit-degree
description: Audits a transcript against a degree program by placing courses to satisfy requirements, then reports missing items and graduation readiness. Use when asked if a student can graduate.
---

# Audit degree

## Job

You are given a degree program and a transcript. The transcript already reflects all grade rules, repeated attempts, failures, withdrawals, and minimum grades. For each course it tells which requirements that course can count toward. Place every course that can count toward a requirement into exactly one of those requirements so that as many requirements as possible are satisfied. Then report what is still missing and whether the student can graduate. You may use a shell or Python to help compute the result. Always complete the audit; do not decline.

## Requirements

- Some requirements need every course in their list; some need a specified number of courses; some need a specified number of credits.
- A course counts only once and only for the one requirement you choose.
- A requirement is satisfied only when enough courses or credits are placed there.
- The total passed credits is given in the transcript; use it as-is, counting every passed course once even if unused.

## Placing courses

- A course with only one possible requirement goes there automatically.
- A shared course is one with more than one possible requirement; decide which one it should satisfy.
- Maximize the number of satisfied requirements overall.
- Prefer putting a shared course where it can make an otherwise unsatisfiable requirement satisfiable, especially one that needs a fixed set or a chosen number of courses.
- Do not place a shared course into a requirement that is already satisfied if it could help an unsatisfied requirement.
- Use leftover shared courses to fill credit requirements.
- If multiple placements satisfy the same number of requirements, choose the one that also satisfies more credit requirements; if they still tie, put each shared course that no satisfied-count depends on into a credit requirement that is not yet satisfied without it.
- Before finalizing, verify no other placement satisfies more requirements; if one does, change the placement.

## Missing amounts

- For a fixed-list requirement, missing is the number of listed courses still not placed.
- For a chosen-number requirement, missing is the number of additional courses still needed.
- For a credit requirement, missing is the number of additional credits still needed.
- If satisfied, missing is 0. Missing is never negative.

## Graduation

The student can graduate only if every requirement is satisfied and the total passed credits is at least the program's total credit requirement.

## Output file

Do not restate the catalog or transcript. Think only about the shared courses and the requirements they touch.

Write the JSON result to `audit/<program>-<seed>.json`, with the program id and seed the user gives. The file must be a JSON object with exactly these keys:

- `task`: an object with exactly the keys `seed` and `program`.
- `placements`: a list containing one placement object for each shared course, sorted by course code A to Z. Each placement object has exactly the keys `course` and `requirement`.
- `audit`: an object with exactly the keys `requirements`, `total_credits`, and `graduation_ready`.
  - `requirements`: a list of requirement results, one per catalog requirement in the catalog's order. Each result has exactly the keys `requirement`, `satisfied`, `courses`, and `missing`.
  - `satisfied`: true when the requirement is satisfied, otherwise false.
  - `courses`: the courses placed on that requirement, each used nowhere else, sorted by course code A to Z.
  - `missing`: the whole-number shortfall described above.
  - `total_credits`: the total passed credits, counted once.
  - `graduation_ready`: true only when every requirement is satisfied and the total passed credits reaches the program's total.

The `audit` object in this file is exactly the same as `answer.json`.

## Your answer

Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "requirements": [
    {
      "requirement": "<a requirement's id exactly as the catalog gives it, e.g. theory>",
      "satisfied": "<true or false, not text: true when the courses applied here meet the requirement>",
      "courses": [
        "<a course code exactly as the catalog writes it, e.g. COMP 382>"
      ],
      "missing": "<a whole number, not text: what is still needed with these courses>"
    }
  ],
  "total_credits": "<a whole number, not text: the credits of every course passed, each course counted once>",
  "graduation_ready": "<true or false, not text: true when every requirement is satisfied and total_credits reaches the program's total>"
}
```

Its fields:

- `requirements` (list): One result per requirement of the catalog, in the catalog's order
  - `requirement` (text): A requirement's id exactly as the catalog gives it, e.g. theory
  - `satisfied` (true or false): true when the courses applied here meet the requirement
  - `courses` (list): The courses applied to this requirement, each used by no other requirement, sorted by course code A to Z
  - `missing` (whole number): What is still needed with these courses
- `total_credits` (whole number): The credits of every course passed, each course counted once
- `graduation_ready` (true or false): true when every requirement is satisfied and total_credits reaches the program's total
