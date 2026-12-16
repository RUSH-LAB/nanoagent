# [ ] degree-audit-checker

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, degree requirements

Difficulty: Hard
  - Reason: The agent reads a full transcript and a requirements page, keeps each retaken course's best grade, checks minimum grades (a P never counts as C- or better), and must place courses listed under several requirements so the most requirements are complete; many small rules, and one wrong placement changes several lines

Skill summary: A student about to graduate gives their transcript and their degree's requirements page; it checks every requirement (such as "complete all of these core courses with a C- or better" or "12 credit hours from these electives"), says which are done and what is still missing, counts the student's credits, and says whether they can graduate

Background (non-technical general description): To graduate, a student must meet every requirement of their degree: a total number of credits, certain required courses, a number of electives from a list, and often a minimum grade. Before applying to graduate, students and their advisers go through the transcript to check nothing is missing. It gets tricky with retaken courses and with a course that could count toward two requirements but may only count once. The rules are summarized in the skill

## [ ] Task prompt

- Example: I'm a senior in computer science and I want to make sure I'm actually done before I apply to graduate. I've attached my unofficial transcript and the degree requirements page. Can you audit me?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any student or adviser at a school with this kind of requirements page can use it, and it can work with other planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any student's transcript against any degree requirements page in this format
- Reasonable: Yes
  - Reason: Students and advisers need to know what is still missing before applying to graduate
- Why this specific skill: It fixes the usual registrar rules: a retaken course counts once with its best grade, a P does not meet a "C- or better", each course counts toward one requirement only, placed so the most requirements are complete
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one line per requirement, the credits and whether the student can graduate, which is what the prompts ask. The expected answer is computed from the case's own requirements.txt and transcript.txt by audit.solve and build_audit, which try every placement of shared courses, not pasted. The line form is in the skill's Output format, but a requirement's name is only said to be as the page writes it and a missing 1 credit line is only implied by the course example
- Too vague, what it would miss: Not too vague; it compares every requirement line, the credits and the graduation line exactly, so a wrong missing count or a wrong placement of a shared course is rejected
- Corner cases: When two placements complete the same number of requirements but leave different missing counts, the skill does not say which to report and the solver keeps the first one it finds; checked in all five cases, every best placement gives the same lines, so no case is affected. The name must be the page's title without the rule in brackets, which the skill does not spell out

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #99 (jackdzi, jd125): add cases 006-010 for baseball-elimination-proof, chord-chart-transpose, crossword-grid-numbering, degree-audit-checker, secret-santa-matcher
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/ (requirements.txt, transcript.txt) and verifiers/verifier_006-010.py added, each calling the shared degree.py/audit.py on the case's files; skill, solver and cases 001-005 unchanged. 006 a retaken course: the best grade counts and its credits count once, exactly 120 credits; 007 pass/fail, C- and D+ against 'C- or better' and 'any passing grade'; 008 a course that fits two requirements must go where everything completes; 009 a CS junior audited against the Economics page; 010 a course counts toward one requirement only, electives 6 credits short
- Review points it touches: Verifier, Corner cases: adds retakes (006), pass/fail and grade thresholds (007), and a course placement that page order gets wrong (008). Task prompt: five more prompts
- Your update:
