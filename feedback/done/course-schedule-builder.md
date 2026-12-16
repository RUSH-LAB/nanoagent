# [ ] course-schedule-builder

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, course registration

Difficulty: Medium
  - Reason: The agent reads a 30-row timetable, checks each wanted course's prerequisites, and tries combinations of sections until none clash and the credits fit; a short script or careful checking does it, and some cases have no schedule, which the agent must say instead of dropping a course

Skill summary: A student lists the courses they want next term and the courses they have already passed; from the university's timetable, it picks one class time (section) for each course so that no two overlap, every course's required earlier courses are passed, and the total credits stay under the limit, or says that no timetable works

Background (non-technical general description): Before each term, a university publishes its timetable: every course, often offered at several times (sections), with its days, hours and the courses you must have passed first. When registration opens, every student has to pick one time for each course they want so that nothing overlaps, which can take a while when popular courses meet at the same hour, and sometimes no combination works

## [ ] Task prompt

- Example: Registration opens tomorrow and I want to take COMP 215, MATH 355, PHYS 101 and DSCI 101 next spring. So far I've done COMP 140, COMP 182 and MATH 212. The spring schedule is attached, which sections should I sign up for?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any student can use it, and it can work together with other advising or planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any student, any wanted courses and any term listing
- Reasonable: Yes
  - Reason: Students really have to pick sections that do not clash and meet the prerequisites
- Why this specific skill: It fixes the usual registration rules, such as an 18-credit limit unless the student says otherwise, only passed courses count as prerequisites, and classes back to back do not clash, and it says never to drop a course to make a timetable fit
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks a schedule the prompt asks for. Any valid schedule is accepted (the skill says any one is fine), judged by schedule.py against the case's CSV, and "No schedule" is expected only when brute force finds none. The line format is stated in the skill
- Too vague, what it would miss: Not too vague; it checks one section of each wanted course, no clash, prerequisites and the credit limit
- Corner cases: The checker also rejects a wanted course that is already completed, which the skill does not state; no case has one. The title Linear Algebra is mapped to MATH 355 by hand in the verifier

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #75 (howardlinn, cl330): Tasks (cc365, cl330): fixes and use cases 006–010 for our ten tasks

- Merged: yes (the merge keeps staff's removal of bloom-memory-auditor, browsing-retry-auditor and dead-end-escape-route)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py): six courses at the 18-credit cap (006), back-to-back classes (007), no possible schedule (008, 010), a course named by a title other titles contain under a 14-credit cap (009); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the new verifiers use the existing solver; the 10-case check passes on the merged branch. Difficulty (Medium): PR reports Codex 4.0 mean tool calls per case
- Your update:

### PR #76 (howardlinn, cl330): Harness pi-already-tried, gpt-oss-120b model, and report (cc365, cl330)

- Merged: yes: its task changes are those of #75; its own part is the pi variant harnesses/pi-already-tried and reports/cc365; benchmark/config.yaml and run.py keep the openai/gpt-oss-120b entry already on the branch
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py): six courses at the 18-credit cap (006), back-to-back classes (007), no possible schedule (008, 010), a course named by a title other titles contain under a 14-credit cap (009); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the new verifiers use the existing solver; the 10-case check passes on the merged branch. Difficulty (Medium): PR reports Codex 4.0 mean tool calls per case
- Your update:
