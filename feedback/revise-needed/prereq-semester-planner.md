# [ ] prereq-semester-planner

**Decision: Revise. The situation is real (a student spreads their remaining courses over semesters, prerequisites first and under a credit limit), but the checker accepts only the one plan the made-up advisors' fill rule gives, which makes it a textbook prerequisite-ordering exercise. Make the goal the student's real one, finishing in as few semesters as possible, have the checker accept any valid plan that does, and take the courses and prerequisites from a real university's catalog**

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, course planning

Difficulty: TBA
  - Reason: TBA

Skill summary: It lays out a student's remaining courses term by term so that prerequisites come first and no term goes over the student's credit limit, or says when that cannot be done

Background (non-technical general description): At universities, degree planning software tells students which courses they still need. Many courses have prerequisites, which must be finished first, and each term has a limit on the credits a student may take. Academic advisors and students use a plan to spread the remaining courses over terms so that the degree can be completed

## [ ] Task prompt

- Example: I'm doing the CS minor part time and can only manage 8 credits a semester. Here's my remaining courses export from the degree planner. Can you lay out which courses I take each semester?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the department's own way of filling a term and its own order of blockers, on the degree planner's export
    - Why bundle: Any student or advisor can use it, and it can work together with other course planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any remaining-courses export and credit limit
- Reasonable: No
  - Reason: The situation is real, but only the plan from a made-up fill rule passes, not any plan that finishes as soon as possible
- Why this specific skill: The audit order, the skip and try later rule and the blocker order are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills would find some valid plan, but not the one the advisors' fill rule gives, and the blocker wording is only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the plan or the blocker the prompt asks for. The expected lines are computed by planner.py with check_catalog, ready_courses and check_plan from the case's CSV and the cap the prompt gives, not pasted. The Semester and Blocked line forms are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; a plan must match term by term and in order, so another valid plan is rejected, as the skill's fill rule requires
- Corner cases: Lines are compared exactly after strip, so "Semester 1: A,B" without the space fails. Course codes are case sensitive. Duplicate course codes or a blank code would raise in the solver, not in a run

Feedback from human on verifiers:

TBA
