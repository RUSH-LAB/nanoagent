# [ ] cash-flow-bridge-auditor

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, corporate finance

Difficulty: Medium
  - Reason: The work is reading a messy cash flow statement file, picking the right line for each of six figures, converting units and comparing them to the draft; the main risk is grabbing a subtotal or the wrong year column, plus exact decimal formatting of the residual

Skill summary: A financial analyst has typed six numbers that explain how a company's cash went from the start of the year to the end; it checks each number against the company's official report and says which ones are wrong

Background (non-technical general description): Think of it like a bank statement: you start the year with some money, money comes in and goes out, and you end with a final balance. Companies publish the same thing for a year in their annual report, split into a few big groups: money from running the business, from buying or selling things like equipment, from loans and shareholders, and from currency changes. Analysts copy these numbers into their own spreadsheets, and a copied number is easy to get wrong, for example by taking a partial total instead of the group's final total. Opera, the web browser company, is one real company whose report is used

## [ ] Task prompt

- Example: I'm putting together the cash walk for my Opera Ltd model and want a second pair of eyes before I send it. For FY2024 in USD millions I have opening cash 93.863, operating 104.977, investing -27.112, financing -37.435, FX -1.469 and closing 126.797. Their cash flow statement from the 20-F is attached. Does my walk match it?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Analysts can use it for any company, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any draft bridge and cash flow statement
- Reasonable: Yes
  - Reason: Analysts do check a draft bridge against the filed statement before sending it
- Why this specific skill: It tells the agent which line of the report each of the six numbers comes from, and how to report the mismatches
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the wrong figures, the corrected closing cash and the residual. Each verifier names by hand which report line each of the six numbers comes from, reads those numbers from the case's CSV, and the student's audit code compares them with the draft written out from the prompt. Every rule and the answer format are in the skill
- Too vague, what it would miss: Not too vague; it compares every issue line, the closing cash and the residual exactly
- Corner cases: The draft value must be copied exactly as typed (for example 1.200), so an agent that writes 1.2 is rejected; the skill says "exactly as the person wrote it". Trailing zeros in the residual follow the most precise draft figure. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #87 (ce52-rice, hw105): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (Opera and DHT cash flow statements); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:
