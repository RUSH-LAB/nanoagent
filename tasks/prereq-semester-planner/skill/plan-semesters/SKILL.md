---
name: plan-semesters
description: Lay out a student's remaining courses term by term from the degree planner's export, prerequisites first and within the student's credit limit per term.
---

# Plan the remaining semesters

## The export

The degree planner exports the courses a student still needs, in the audit's order of priority: `Course`, `Title`, `Credits` and `Prerequisites` (course codes separated by `;`, empty when there are none). Every course on the list is taken; a prerequisite must be finished in an earlier term, not the same one.

## First, can it be planned?

Check, in this order, and report the first that applies instead of a plan:

1. A prerequisite that is not on the list: **unknown prerequisite**, naming every course that lists one.
2. A course worth more credits than the student's limit per term: **over the cap**, naming every such course.
3. Courses whose prerequisites loop back on themselves, so they can never be taken (directly or through a chain): **prerequisite loop**, naming every course caught in or behind the loop.

Name the courses in the export's order.

## The plan

Build it one term at a time, as the department's advisors do:

1. The courses ready this term are those not yet taken whose prerequisites were all taken in earlier terms.
2. Go through the ready courses in the export's order and add each one that still fits under the credit limit. A course that does not fit is skipped, and later ready courses are still tried: a smaller one may fit.
3. Start the next term, until every course is placed.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own. For a plan, one line per term, first term first, its courses in the order added:

```
<answer>
Semester 1: MATH 101, COMP 140
Semester 2: MATH 102
</answer>
```

When the list cannot be planned, the only line is `Blocked: <unknown prerequisite | over the cap | prerequisite loop>: <course>, <course>, ...`.
