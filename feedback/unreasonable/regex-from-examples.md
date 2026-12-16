# [ ] regex-from-examples

**Decision: Drop. Developer-only work writing a form field's regular expression; these are textbook regex exercises (an IP address part, a 24-hour time, a version number, a hex colour) any model writes without the skill, and the validator's restricted pattern language is made up**

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code writing, form validation

Skill summary: It writes the validation pattern for a form field from a description of its format, so the pattern accepts exactly the values the format allows and works in the validator's restricted pattern language

Background (non-technical general description): Regular expressions are compact text patterns used to check that a value, such as a form field or a field in a data schema, has the right format. Developers who write form and schema validation need patterns that accept exactly the valid values and nothing else, and here the validator uses a small, restricted version of the regex language

## [ ] Task prompt

- Example: I'm validating an IPv4 address one octet at a time in our form schema. Can you give me the pattern for a single octet? It's a whole number from 0 to 255 written without leading zeros, so 0 is fine but 00 and 007 aren't.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the validator's own safe regex dialect, with no anchors, a whole-value match and counts up to 20
    - Why bundle: Anyone writing form or schema validation can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any field format, not just the five in the prompts
- Reasonable: No
  - Reason: Developer-only textbook regex exercises with a made-up pattern language
- Why this specific skill: The dialect has refused parts and limits that a pattern must stay inside
- Could other common skills do it: No
  - Reason: The dialect rules are only in the skill, and the prompts do not state them, so a general agent would write anchors or other refused syntax

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the pattern allows exactly the described values. The target pattern is pasted in each verifier, and the check decides equality on every string with an automaton (engine.py). The dialect and the Pattern line format are stated in the skill
- Too vague, what it would miss: Not too vague; it finds the shortest string one pattern accepts and the other rejects, so a pattern that only fits the examples fails
- Corner cases: A correct pattern that needs more than 4000 states or 20000 state pairs is rejected as too complex to compare, and the skill does not state this. Two spaces after Pattern: would be read as part of the pattern

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #53 (Easy-Bob, zs56): Tasks: use cases 006-010 for four tasks and the new transit-fare-check task (zs56)
- Merged: yes
- What changed: added use cases 006-010 (five more field formats: a Canadian postal code, US phone numbers in exactly two forms, a DD/MM birthday with only real days (29/02 allowed), a 0-100 discount percentage with at most two decimals, warehouse bin locations from a handbook section; verifier_006.py-010.py). Skill, cases 001-005 and the solver unchanged.
- Review points it touches:
  - Decision (drop: developer-only, textbook regex exercises): not addressed.
  - Difficulty: PR's Codex pilot 10/10 right, 3.2 mean tool calls.
- Your update:
