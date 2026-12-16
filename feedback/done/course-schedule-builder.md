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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (filed in done/, no issue blocking) | Still holds: the PRs only add cases 006–010; skill, plan.py and schedule.py are unchanged (`git diff 5e473e8e4 HEAD` touches only use-cases/006–010 and verifier_006–010.py) |
| Task prompt | Natural student request naming courses by code, with the term CSV attached | Still natural, and more varied: 006 opens "I'm a sophomore planning fall and it's a heavy one. I want Functional Programming, CAAM 334, ..."; new cases mix titles and codes and give their own context (lab job, pre-med, flying home) |
| Skills | build-schedule: no clash (back to back is fine), only completed courses count as prerequisites, 18-credit cap unless the student gives another, never drop a course, `<answer>` format | Unchanged |
| Verifier | Code: any valid schedule accepted by schedule.problems against the case CSV; "No schedule" only when brute force finds none | Unchanged and still computed by code from each case's own CSV (plan.py:42-46); the new verifiers pass COURSES, COMPLETED and MAX_CREDITS read from the prompt, with titles mapped to codes by hand (verifier_006.py:7 COMP 301, MATH 355, ECON 200, LING 200) |
| Use cases | 001-005 on 30-row listings | 001-010: 006–010 use larger 86–95-row listings and differ in substance: 006 six courses at exactly 18 credits; 007 forces the only back-to-back pair (DSCI 301-001 ends 2:15, STAT 405-001 starts 2:15); 008 has no schedule because COMP 382 needs MATH 212, which the student wants in the same term; 009 uses titles that other titles contain ("Linear Algebra" vs Honors Linear Algebra and ODE and Linear Algebra) under a 14-credit cap; 010 has no schedule from times alone (five courses, four non-overlapping time slots). Weak spot: in 009 the four courses total exactly 14 credits (4+4+3+3), so the 14 cap is never binding; ignoring it gives the same answer |
| Difficulty | Medium | Still Medium; listings are three times larger and 008/010 add two no-schedule cases with different causes; PR reports Codex 4.0 mean tool calls per case |

- Open points from the staff review: (1) the checker rejects a wanted course that is already completed, which the skill does not state: still open (schedule.py:52-53; skill/build-schedule/SKILL.md has no such rule), but no case 001–010 has a wanted course among the completed ones, so no answer depends on it. (2) Titles mapped to codes by hand in the verifier: still the case and now used in 006–010 (e.g. verifier_009.py:7 ENGL 272 for "Introduction to Creative Writing"); the mappings match the CSV titles.
- New problems: 006–010 listings share one generated catalog (the same ~30 courses with reshuffled sections, instructors and rooms across fall 2027 and spring 2028), so the data is synthetic in the same style as 001–005, not a real registrar export; the 14-credit cap in 009 does not change the answer (see Use cases). `./run.sh check task=course-schedule-builder` fails only on the expected "exactly 001.json ... 005.json" line.
- **Suggested decision: done** — The PRs add five cases that each test a different rule from the skill (cap at 18, back to back, same-term prerequisite, title lookup, infeasible times) with code-computed answers; making the 009 cap decide the answer would be a small fix, not a blocker.
