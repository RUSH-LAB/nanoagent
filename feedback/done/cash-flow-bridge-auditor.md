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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (box not ticked) | Still holds. Only cases 006-010 were added. SKILL.md, audit.py, bridge.py and cases 001-005 are unchanged. |
| Task prompt | Natural: an analyst asks for a check of a six-figure cash walk against the attached 20-F statement | Still natural: "I'm checking the first year of our DHT history. My FY2021 cash walk in USD millions runs from 68.641 to 60.658…" Three of the prompts point at the error, though: 007 "The FX line is giving me trouble", 009 "check the signs", 010 "I moved some vessel proceeds between sections". |
| Skills | audit-cash-bridge: which statement line gives each figure, plus number-wise comparison, the residual's decimals and a fixed answer format | Unchanged. |
| Verifier | The student's audit code compares the draft with figures that bridge.py reads from the case's CSV, using row labels written by hand | Unchanged, and still computed by code from each case's own CSV (other year columns: 2021, 2022, 2023). It checks no rule that the skill does not state. |
| Use cases | 001-005 | 001-010. The new cases reuse the four statements from 001-005 byte for byte, with other years. New in substance: 006 has no errors and FX `0.00` against `-`, 007 takes the FX gain inside operating (-0.171) instead of the effect line (-0.667), which is the trap the skill names, 008 swaps opening and closing, and 010 has a 4-decimal residual `0.0000`. Weak cases: 009 (signs flipped) repeats 005's sign flip, and 010 (an offsetting move, still ties) repeats 002. |
| Difficulty | Medium | Medium. The year column changes in every new case, but the hints in 007, 009 and 010 make those three a little easier. |

- Open points from the staff review: the draft value must still be echoed exactly (bridge.py:66 uses `issue.proposed_value`), which matters for 010's `137.9060`. The residual's trailing zeros still follow the most precise draft figure (006 `0.000`, 010 `0.0000`), as the skill states. Both are unchanged and stated in the skill, so nothing is open.
- New problems: none blocking. The prompts for 006-010 never say a statement is attached ("against the statement", "against the accounts"), but the CSV is attached in every case. The PR note above says the new cases use only "Opera and DHT cash flow statements", but 007 uses Grindrod and 008 uses Scorpio Tankers. `./run.sh check task=cash-flow-bridge-auditor` reports only the expected "exactly 001.json ... 005.json" problem. Every verifier's EXPECTED computes without error (006 has no issue lines. 007: FX. 008: opening and closing. 009: financing and FX. 010: operating and investing).
- **Suggested decision: done**: the new cases use real filed statements, the answers are computed by code from each case's own file, and 006-008 test new mistakes. The leading hints in 007, 009 and 010 and the overlap of 009 and 010 with 005 and 002 are minor.
