# [ ] schema-call-check

**Decision: Drop. Developer-only work debugging an AI agent's tool calls; any JSON Schema validator library already checks a call against its schema, and the error names, the order and the combining rules are the author's own, on made-up tools and calls**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, tool call schemas

Skill summary: An AI model calls tools by filling in their inputs; it checks each logged call against each tool's description of allowed inputs and lists every mistake

Background (non-technical general description): AI agents call external tools by writing arguments in JSON, and each tool declares a JSON schema, which is a formal description of the parameters it accepts and their types. Developers who debug agents check logged calls against these schemas to find malformed ones. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Our room-booking agent has been throwing errors. I exported its tool definitions and the calls it made, both attached. Which calls don't match their schemas, and what's wrong with each?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this log format (tools.json and calls.jsonl) and uses its own strict typing and rule names
    - Why bundle: Anyone testing a model's tool calls can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any tool definitions and call log in this format
- Reasonable: No
  - Reason: Developer-only work that any JSON Schema validator library already does
- Why this specific skill: Strict typing (4.0 is not an integer, null is always wrong) and the violation names and order are set by the skill
- Could other common skills do it: No
  - Reason: A common JSON schema validator would coerce or accept 4.0 as an integer and does not use these rule names, which are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every call's violations. The expected lines are computed from the case's tools.json and calls.jsonl by the student's judge (calls.py), keeping real numbers as written, and the format and sort order are in the skill
- Too vague, what it would miss: Not too vague; every call's line must match exactly, including the order of violations
- Corner cases: A call whose arguments repeat a key makes the solver raise an error (read_object), which the skill does not mention, and a call to a tool not in tools.json would raise a KeyError

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #56 (23saraw, NetID not given in the PR; Sara Wan): Add use cases 006-010 to bill-split, meal-plan-grocery, schema-call-check, tool-index and word-guess
- Merged: yes
- What changed: added use cases 006-010 (30-38-call logs from five agent domains: shopping, cloud ops with PascalCase parameters, analytics arrays, travel enums, a coding agent; one with an integer enum written 1.0; verifier_006.py-010.py). Skill, cases 001-005 and the solver unchanged.
- Review points it touches:
  - Decision (drop: developer-only, any JSON Schema validator does it, author's own error names): not addressed.
  - Difficulty: PR's Codex pilot 10/10 right, 4.0 mean tool calls.
- Your update:
