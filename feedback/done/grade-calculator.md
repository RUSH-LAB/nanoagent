# [ ] grade-calculator

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, course grading

Difficulty: Medium
  - Reason: Several rules are applied to every student (weights, dropping the lowest, late penalties taken off in points, a blank score counting as 0, the course's own letter cutoffs and the incomplete rule), and one slip changes a letter

Skill summary: At the end of a term, a teacher gives it the course syllabus (how much quizzes, labs and exams count, which lowest scores are dropped, how many points late work loses, and the letter cutoffs) and the gradebook with every score; it works out each student's final percentage and letter grade and saves them in a spreadsheet; for example, in BIO 101, Maya's quizzes average 90 after dropping her lowest, her labs 86.67 and her exams 85, so with weights 20%, 30% and 50% she gets 86.50, a B

Background (non-technical general description): A course's syllabus sets how final grades are worked out: categories such as homework and exams carry weights, some lowest scores may be dropped, late work loses points, and percentages map to letter grades. Instructors and teaching assistants do this calculation for every student from the gradebook, and small mistakes in the rules change results

## [ ] Task prompt

- Example: Hi! Semester's over and I need the final grades for my BIO 101 section. The syllabus and the gradebook are in this folder. Can you put the grades in a grades.csv for me?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any teacher or TA can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any course that has a syllabus and a gradebook in this format
- Reasonable: Yes
  - Reason: A teacher needs final grades from a syllabus and a gradebook, and the late penalties and drops are easy to get wrong by hand
- Why this specific skill: It applies a syllabus's rules the same way every time: late penalties taken off in points, a blank score as 0, the lowest scores dropped after penalties, and a student missing a whole category marked incomplete. The course's own weights and cutoffs come from its syllabus
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the grades.csv the prompt asks for. The expected rows are computed from the case's syllabus.txt and gradebook.csv by the solver in verifiers/grades.py and rules.py with exact fractions. The header, two decimals, INC rows and student order are all stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every student's name, percent and letter exactly and in order
- Corner cases: The skill's rounding rule (cut each category to 6 decimals, then round the final to 2) never changes a result: recomputing all 5 cases with exact math gives the same 44 rows, so plain correct math passes. A student whose percentage is 85.875 style ties is handled by exact fractions with half up as the skill says. Cells and blank lines are whitespace stripped (grades.py:61), which the skill does not mention but it only makes the check more lenient. Equal lowest scores are dropped by name order (rules.py category_percent), which cannot change the mean

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #58 (chloep23, NetID not given in the PR; Chloe Park): Chloe Park: added library-fines task and cases 006–010 for four existing tasks
- Merged: yes
- What changed: added use cases 006-010 (syllabus and gradebook export for PSYC 220, SPAN 201, CS 150 lab section and two more courses, each writing grades.csv; verifier_006.py-010.py). Skill, cases 001-005 and the solver unchanged.
- Review points it touches:
  - Difficulty (medium): PR's Codex pilot over 4 mean tool calls (the PR gives 4.2-6.9 for its tasks other than thrift-markdown).
- Your update:
