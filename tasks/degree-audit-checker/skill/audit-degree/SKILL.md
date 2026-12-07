---
name: audit-degree
description: Audit a student's transcript against their degree requirements, say what is still missing and whether they can graduate.
---

# Audit a degree

A student gives you their unofficial transcript (every course attempt, term by term, with its credits and grade) and their program's degree requirements page (the total credit hours, then each requirement with its rule, its lowest accepted grade and the courses that may count toward it). Audit them as the registrar would.

## Grades

The grade order, best first, is A, A-, B+, B, B-, C+, C, C-, D+, D, D-, then P (pass), F and W (withdrawn).

- **Retakes.** A course taken more than once counts once, with its best grade, wherever it was earned; the other attempts count for nothing.
- **Passing.** F and W are not passed. Every other grade is.
- **Minimum grade.** A course counts toward a requirement only if its best grade is at or above the requirement's lowest accepted grade. "C- or better" takes A to C- only. "Any passing grade" takes every passed grade, P included. P never meets "C- or better".

## Requirements

- "Complete all of these": every listed course. "Complete two of these": that many listed courses. "12 credit hours from these": listed courses whose credits add up to at least 12.
- **One requirement per course.** Each course counts toward at most one requirement, even when it is listed under several. Where a course could go to more than one, place it so that as many requirements as possible are complete.
- What a requirement still needs, with the courses placed there: for a course rule, how many more courses; for a credit rule, how many more credit hours.

## Credits and graduation

The student's credits are the credits of every course they passed, each course once however often they took it, whether or not it counts toward a requirement. They can graduate only when every requirement is complete **and** their credits reach the total the page asks for.

## Output format

Give the audit in a sentence or two, then end your reply with `<answer>` on a line of its own, then one line per requirement in the page's order, then `Credits: ` and the student's credits, then `Can graduate: yes` or `Can graduate: no`, then `</answer>` on a line of its own. A requirement's line is its name as the page writes it, a colon and `complete`, or `missing ` and what it still needs: `missing 1 course`, `missing 2 courses`, `missing 4 credits`. For example:

```
<answer>
Computer Science Core: complete
Upper-Level Electives: missing 3 credits
Theory: missing 1 course
Credits: 117
Can graduate: no
</answer>
```
