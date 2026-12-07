---
name: build-schedule
description: Pick one section of every course a student wants next term from the registrar's schedule, or tell them no schedule fits.
---

# Build a term schedule

A student tells you the courses they want next term and the courses they have already completed, and gives you the registrar's schedule export for the term: a CSV with one row per section, giving the course (`Subject` and `Course`, together a code like `COMP 215`), its `Section` (`001`, `002`, ...), `Title`, `Credits`, `Days`, `Time` and `Prerequisites`. A student may name a course by its title instead of its code.

`Days` uses M, T, W, R (Thursday) and F; a section meets at its `Time` on every one of its days. `Prerequisites` lists the courses to have passed first, joined by `and`; all of them are needed.

## What makes a schedule

Choose exactly one section of every course the student wants, so that:

- **No clash.** No two chosen sections meet on a shared day at overlapping times. Sections back to back do not clash: one ending at 10:50 and another starting at 10:50 is fine.
- **Prerequisites.** Every prerequisite of every wanted course is among the courses the student has completed. A course in progress or wanted this same term does not count.
- **Credits.** The total credits are at most 18, the usual limit for a term, unless the student says their limit is different (an approved overload, or a lower cap of their own); then use theirs.

If one schedule fits, any one is fine. If none fits, say so: never drop a course or swap in another to make it work. Explain briefly what stands in the way.

## Output format

End your reply with `<answer>` on a line of its own, then one line per wanted course holding the chosen section as the course code, a dash and the section number (for example `COMP 215-002`), the lines in alphabetical order of course code, then `</answer>` on a line of its own. If no schedule fits, put the single line `No schedule` between `<answer>` and `</answer>` instead.
