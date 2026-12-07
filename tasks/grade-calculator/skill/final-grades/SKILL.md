---
name: final-grades
description: Work out every student's final percentage and letter grade from a course's grading policy and its gradebook export.
---

# Final grades from a syllabus and a gradebook

You have the course's grading policy (`syllabus.txt`): each category's weight and how many of its lowest scores are dropped, the late penalty and the letter cutoffs. You also have the gradebook export (`gradebook.csv`), one row per student per assignment, with columns `Student`, `Category`, `Assignment`, `Score`, `Out of` and `Days late`. A blank `Score` means nothing was turned in; a blank `Days late` means on time. Work with exact numbers until a step says to cut or round.

## The rules

1. **Assignment percentage.** 100 × score ÷ out of. A blank score counts as 0, not as missing.
2. **Late penalty.** A late assignment loses the policy's percentage points for each day late, up to the policy's maximum, and never goes below 0%. The penalty is in percentage points taken off the percentage, not a share of it: a 90% two days late at 5 points a day is 80%, not 81%.
3. **Drop the lowest.** In each category, drop the number of lowest percentages (after penalties) the policy says, but always keep at least one assignment.
4. **Category percentage.** The mean of the percentages kept, then **cut** (not rounded) to 6 decimals: 83.3333339 becomes 83.333333.
5. **Final percentage.** Weight each category's cut percentage by its weight, add them up and divide by 100. Use the cut values, not exact ones: the result can differ in the last cent. Round to 2 decimals, halves up: 85.875 becomes 85.88.
6. **Letter.** Compare the rounded percentage with the syllabus's own cutoffs, which are often not 90/80/70/60. The student gets the highest letter whose cutoff they reach, reaching it exactly included. Below the D cutoff is F.
7. **Incomplete.** A student with no assignment at all in some category gets no percentage and no letter: they are incomplete.

## Output format

Save `grades.csv` in the working folder with the header `student,percent,letter` and one row per student, in the order the students first appear in the gradebook. Each row has the name exactly as the gradebook writes it, the percentage with exactly two decimals (e.g. `90.00`) and the letter. An incomplete student's row has an empty percent and the letter `INC`:

```
student,percent,letter
Name,90.00,A
Other,,INC
```

Leave `syllabus.txt` and `gradebook.csv` as they are.
