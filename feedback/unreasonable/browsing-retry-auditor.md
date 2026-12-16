# [ ] browsing-retry-auditor

**Decision: Drop. This is debugging work for the developers of a web agent, not something a person needs in daily life; the rules that decide the answer (which URL parts to ignore, what counts as a retry) are invented for the task**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, web agent logs

Skill summary: It reads a web-browsing agent's run log to find which actions were retried after failing and how many further attempts each one got

Background (non-technical general description): Web-browsing agents are AI systems that click, type and navigate websites to do tasks such as shopping, and their runs are recorded in a log of every action and outcome. Actions often fail because of slow pages or missing elements, and agents may try again. Developers audit these logs to see what was retried and how persistently, for reliability and cost

## [ ] Task prompt

- Example: Our shopping agent ran against staging overnight and its trace is attached. Which actions did it retry after they had failed, and how many times each?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The page state rules, with their own list of noise parameters, are the team's way of comparing pages
    - Why bundle: Anyone who tests web agents can use it, and it can work together with other log or testing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any run log in a JSON Lines, text or CSV form
- Reasonable: No
  - Reason: Only the developers of the agent would ask this, and the rules for the answer are invented for the task
- Why this specific skill: The list of noise parameters and what counts as a retry are set by the skill
- Could other common skills do it: No
  - Reason: Other skills would not know which URL parameters are noise or that every attempt after the first failure counts as a retry

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each retried page and action with its count. The expected answer is computed by the retry counter in log.py from the case's log file, read by a parser for each of the three formats in audit.py. Every rule and the line format are in the skill
- Too vague, what it would miss: Not too vague; it needs every expected line exactly once and no other line
- Corner cases: The text parser only reads INFO lines in one fixed shape, so a step line in another shape would be silently skipped; the case's own log matches it. An action containing a pipe would break the line split. Otherwise none found

Feedback from human on verifiers:

TBA
