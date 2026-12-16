# [ ] argument-validity

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, propositional logic

Difficulty: Medium
  - Reason: The job is turning a short everyday argument into logic and checking every true/false case with a tiny script; the wording traps (only if, unless, either-or, premises that cannot all be true) are what can trip a model

Skill summary: Using the rules of logic, it judges whether the conclusion of an everyday English argument follows from its premises, and whether the premises contradict each other

Background (non-technical general description): Logic has fixed rules for reasoning. An argument is valid if its conclusion follows from its premises by these rules, even when the premises are false in real life. For example, "All cats can fly. Tom is a cat. So Tom can fly." is valid. People often get this wrong because words such as "only if", "unless" and "or" are easy to misread. The rules for reading them are summarized in the skill

## [ ] Task prompt

- Example: is this valid? you can vote only if you're registered, and you're registered only if you sent in the form. Dana didn't send in the form, so Dana can't vote.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone checking an everyday argument can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any argument in plain English, not just these prompts
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It fixes how plain English is turned into logic (only if, unless, inclusive or) so every answer reads the same way
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks valid or invalid and consistent or inconsistent for each argument. The verdicts are computed by logic.evaluate_argument from formulas the task author wrote for each case (validity.py:15-27), not from the prompt text, and case 004's six arguments are written from its worksheet PDF. The line format is the skill's Output format
- Too vague, what it would miss: It only checks the two verdict words per argument, so a wrong formalization that lands on the same verdict, or a lucky guess in a single-argument case, is accepted
- Corner cases: Spaces around : and , are normalized (validity.py:50), but valid and invalid must be lowercase. In case 005 an exclusive reading of Either Tom or Ana makes the premises inconsistent, which the verifier rejects as wrong. None other found

Feedback from human on verifiers:

TBA
