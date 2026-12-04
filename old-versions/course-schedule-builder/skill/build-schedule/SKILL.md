---
name: build-schedule
description: Finds a conflict-free course schedule with prerequisites and credit limits. Use it when asked to choose one section for each wanted course.
---

# Build schedule

## Task

You are given a message containing a complete course catalog, a list of wanted courses, a list of completed courses, and a maximum allowed total number of credits. Choose exactly one section for every wanted course so that the resulting schedule is valid, or conclude that no valid schedule exists.

Use only the data supplied in the message. You may use your own tools, such as a shell or Python, to enumerate and check combinations.

## Conventions

- Weekdays are M, T, W, R, F; R is Thursday.
- Times are in 24-hour HH:MM.
- A section meets on every weekday listed for it.
- A section occupies the time from its start time up to, but not including, its end time. A section ending at the exact time another starts does not overlap it.
- Credits are used as given for each course. No rounding is needed.

## Validity rules

A schedule is valid only when all of the following hold:

- It contains exactly one section of each wanted course and no other sections.
- No two chosen sections overlap: if the two sections share any weekday, their meeting intervals must not overlap.
- For every wanted course, every prerequisite listed for that course appears in the completed courses list.
- No wanted course appears in the completed courses list.
- The sum of the credit values of the selected courses is less than or equal to the maximum allowed total credits.

## Finding the answer

Search combinations of one section per wanted course. If a wanted course has no section, or a wanted course is already completed, no valid schedule can exist.

If at least one valid combination exists, report true and the section identifiers of one valid schedule. If no valid combination exists, report false and no section identifiers. If several schedules are valid, any one is acceptable.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "found": <true or false: whether some choice of sections fits every wanted course>,
  "section_ids": [
    "<a section identifier exactly as the catalog writes it>"
  ]
}
```

Its fields:

- `found` (true or false): Whether some choice of sections fits every wanted course
- `section_ids` (list): One section of each wanted course; empty when none fits

List `section_ids` sorted A to Z in plain character order.
