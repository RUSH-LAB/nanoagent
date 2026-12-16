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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Done (title box unticked); no open issues raised | Still holds; PR #58 only added cases 006-010 and their one-line verifiers |
| Task prompt | Natural: "Hi! Semester's over and I need the final grades for my BIO 101 section..." | Still natural and varied in voice, e.g. 009: "grading ECON 110 for the professor. the gradebook export came out sorted by assignment instead of by student, sorry about that." Hints like 006's late transfer and 008's missed oral exam are what a teacher would say, not instructions |
| Skills | Bundle `final-grades`: points-off late penalty, blank = 0, drop after penalties, keep one, cut to 6 decimals, round half up, own cutoffs, INC | Unchanged (no diff in skill/) |
| Verifier | Solver in grades.py/rules.py with exact fractions; the cut-to-6-decimals rule never changed a result | Same solver, called by verifier_006-010.py with `solve("00N")` from the case's own syllabus.txt and gradebook.csv. Every rule it applies is in the skill. But the cut rule now decides 3 rows (see New problems) |
| Use cases | 001-005 | 001-010. New ones differ in substance: 006 (4 categories, a student with one lab, so "drop 1 but keep one"), 007 (20 pts/day up to 100, the only case where dropping before penalties changes a row), 008 (a student with no Oral Exams row → INC), 009 (gradebook sorted by assignment, tests first-appearance order), 010 (5 categories, 12 students, 288 rows, non-standard 93/83/73/63 cutoffs). Course data is realistic; no weak case |
| Difficulty | Medium | Still medium; 010 is the largest case. PR's Codex pilot averaged over 4 tool calls |

- Open points from the staff review: none were raised. The review's corner-case note "the rounding rule ... never changes a result" (line under Verifier, Corner cases) holds for 001-005 only; it no longer holds for the task as a whole (below).
- New problems:
  - Rule 4's cut to 6 decimals (skill/final-grades/SKILL.md, rule 4-5) now changes the answer in 3 rows: 007 Ben Carter expected 52.12 (exact math 52.13), 009 Ravi Kumar 77.37 (77.38), 009 Nadia Petrova 89.12 (89.13). Letters are unchanged, but the verifier compares the percent exactly, so a run that computes the exact percentage and rounds half up fails 007 and 009. The skill does state the rule and says "the result can differ in the last cent", so this is checkable instruction following, not a hidden rule; but it is an implementation convention no real syllabus states, so staff should decide whether a one-cent truncation artifact should decide two cases.
  - Other plausible mistakes do change answers in the new cases (recomputed independently): proportional instead of points-off penalty changes 1-3 rows in each of 006-010; blank as missing changes 006, 008, 010; ignoring drops changes every new case; 90/80/70/60 instead of the course's cutoffs changes 007 and 010.
- **Suggested decision: done** — cases 006-010 are distinct, realistic and verified from their own files by code; the only point for staff is whether the stated cut-to-6-decimals rule should be the thing that fails 007 and 009 (if not, move from done to revise-needed and drop rule 4's cut so exact math is expected).
