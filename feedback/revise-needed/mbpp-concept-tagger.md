# [ ] mbpp-concept-tagger

**Decision: Revise (small fix). The task is realistic (a teacher labelling real MBPP solutions with the ideas they practise, by the course's rules), but the answer key's file order depends on the computer it runs on: case 004's Node.py sorts after divisor.py on Windows (capitals ignored) and first on Linux, so a right answer can fail on order alone. Match the answer lines by file name, or make the skill and the key both use plain character order**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, programming education

Difficulty: Medium
  - Reason: The agent must apply the course's ten rules exactly to every file, where several go against intuition (a comprehension is not a loop, an if inside a comprehension is not a conditional, importing re counts as both regex and import), which is safest by reading the code's structure in code rather than by eye

Skill summary: A teacher building a set of Python practice problems has a folder of solutions and wants each labelled with the programming ideas it uses (loops, recursion, regular expressions, classes and so on), following the course's list of ten ideas and how each is recognized in the code; for example, a solution that calls itself is labelled recursion, and one that uses Counter from the collections library is labelled dict_or_set and import

Background (non-technical general description): MBPP is a well-known public collection of about a thousand short Python problems with solutions. Teachers who reuse such problems for practice sets or a problem bank label each solution with the ideas it practises, so students can be given problems on loops, recursion and so on

## [ ] Task prompt

- Example: I'm putting together a Python practice set from MBPP and want each solution in this folder tagged with the concepts it uses, following our rubric. Can you go through them?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It depends on the course's own rubric of ten concepts, each defined by a syntax rule, and its own order of tags
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any folder of Python solutions
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The tags follow a fixed rubric where each concept is decided by syntax alone
- Could other common skills do it: No
  - Reason: The rubric and the tag order exist only in the skill, so a generic skill could not know when "loop" or "dict_or_set" applies

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one line of tags per file as the prompt asks. The expected tags are computed from each .py file by concepts() in tagger.py (ast walk), and the rubric order and none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every file's exact tag list and order, and the number of lines
- Corner cases: The answer lines must be in file-name order, and the key's order depends on the computer it runs on: case 004 has Node.py, and on Windows the key sorts it after divisor.py (ignoring capital letters) while on Linux it comes first, so a right answer can fail on order alone; the skill only says "sorted by file name". The check should match lines by file name, or the skill and key should both use plain character order. Whitespace is normalized, so extra spaces pass. A call to any method named set, dict or Counter counts (self.set(...) too), which matches the skill's "as an attribute". A file the verifier's Python cannot parse would crash it. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #48 (aneesha2500, an127): Tasks of an127: cases 006-010 for four tasks, a rounding fix, and new task harness-run-comparison
- Merged: yes
- What changed: added use cases 006-010 (use-cases/006.json-010.json, files/006-010/ with MBPP test-split solutions and, in 006, a non-.py assignment sheet; verifiers/verifier_006.py-010.py using the existing tagger.py). Skill, cases 001-005 and tagger.py unchanged.
- Review points it touches:
  - Decision (revise, small fix: answer order depends on the computer's file-name sort, case 004's Node.py): not addressed; tagger.py and the skill's "sorted by file name" are unchanged.
  - Verifier, Corner cases: unchanged; the new cases add look-alikes (self.items.pop() in a method, if inside a comprehension, set(...), a non-.py file in the folder), a 10-file batch and an all-none batch.
  - Difficulty: PR's Codex pilot 10/10 right, 4.9 mean tool calls.
- Your update:
