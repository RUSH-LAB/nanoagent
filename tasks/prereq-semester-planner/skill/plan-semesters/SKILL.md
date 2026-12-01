---
name: plan-semesters
description: Plans every course into semesters respecting prerequisites and credit caps. Use it when asked to schedule courses from a catalog into a valid term sequence.
---

# Plan semesters

## Job

You are planning a complete course catalog into semesters. Every course must be placed in a semester after all of its prerequisites, each semester's total credits must not exceed the credit cap, and no semester may be empty. Use only the data in the message; do not look up external information. You may use a shell, Python, or other available tools to compute the plan.

## Input conventions

- The message describes the complete catalog and the credit cap in ordinary English.
- The catalog lists every course with its code, its credits, and its prerequisites.
- The credit cap is the maximum total credits allowed in one semester.
- Course codes must be preserved exactly as written.
- Credits are used exactly as given; do not round, weight, or convert them.

## Blocker precedence

Before making semesters, check whether the catalog has any of these problems. If more than one exists, report only the highest-priority one and leave semesters empty:

1. Unknown prerequisite — a course names a prerequisite that is not a course in the catalog.
2. Course over the cap — a single course has more credits than the credit cap, so it can never fit.
3. Cycle — following prerequisite links from some course eventually leads back to that course, so no valid order exists.

If any of these problems exists, report it and do not produce a semester plan.

## Greedy semester construction

If there is no blocker, build semesters as follows:

- Start with no courses placed.
- Create one new semester at a time.
- In each new semester, scan the catalog in its given order.
- Add a course to the current semester if all of its prerequisites are in earlier semesters and its credits still fit within the cap.
- If a course is ready but adding it would exceed the cap, skip it and reconsider it in a later semester.
- A course placed in the current semester does not satisfy prerequisites for other courses until the next semester.
- Stop when every course has been placed exactly once.

## Ordering and tie-breaking

- Always scan courses in the catalog's given order.
- When several courses are eligible, take them in that same order.
- Semesters are listed in the chronological order in which they are built.
- Within a semester, list the course codes in the order they were added.
- When there is no blocker, `blocker` is null; when there is one, `semesters` is an empty list.
- Do not create empty semesters.
- Every semester's total credits must be at most the credit cap.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "blocker": "<one of unknown_prerequisite, course_over_cap, cycle, or null>",
  "semesters": [
    {
      "courses": [
        "<string>"
      ]
    }
  ]
}
```

Its fields:

- `blocker` (one of `unknown_prerequisite`, `course_over_cap`, `cycle` or null)
- `semesters` (list)
  - `courses` (list): The codes taken this semester
