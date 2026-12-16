# [ ] houston-crash-qa

**Decision: Revise. The need is real (safety planners, journalists and residents ask questions like these about crash records), but the crash files are generated to look like an export, not real. Rebuild the cases on real public crash records for Houston freeways, such as TxDOT's Crash Records Information System (CRIS) public extracts, keeping the questions plain and the answers computed from every row, with the skill's word meanings (serious, injury crash, weekend, rates as shares) matched to the real columns**

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, traffic crashes

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone attaches a spreadsheet of Houston freeway crashes (one row per crash: date, hour, road, how serious, vehicles, injuries, weather, day or night) and asks one question about it; it works out the answer from every row, for example which road had the most serious crashes (I-10), in which weather a crash is most likely to injure someone (rain), or which hour has the most weekend crashes (4pm and 7pm tie)

Background (non-technical general description): Cities and transport agencies publish traffic crash records for freeways, and analysts, journalists and safety planners use them to see when and where crashes happen and how serious they are. The task is answering plain questions about a crash dataset for Houston, Texas by counting from the records

## [ ] Task prompt

- Example: I've attached our freeway crash export for the first half of 2025. Which road had the most serious crashes?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the Houston export's own columns and values (road names, severity levels, lighting)
    - Why bundle: Anyone with a crash export can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about a crash export in this format
- Reasonable: No
  - Reason: People do ask these questions about crash records, but the crash data is generated, not real
- Why this specific skill: The word meanings (serious means serious or fatal, injury crash, weekend, rates as shares) and the rounding come from the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one answer the prompt asks for. The expected answer is computed from the case's CSV by the answer key in verifiers/crashes.py, with the question picked from a fixed list in each verifier. The number rounding and the tie rule are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; numbers must be equal and category answers must give the same set of values, so a near number or one of two tied values is rejected
- Corner cases: Numbers are compared as floats (ask.py:33), so 12.5 and 12.50 are both accepted, but a percent sign makes it fail. A category answer is compared case insensitively although the skill says to use the export's spelling. The key rounds with Python's round, which is bankers style at exact halves

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #75 (howardlinn, cl330): Tasks (cc365, cl330): fixes and use cases 006–010 for our ten tasks

- Merged: yes (the merge keeps staff's removal of bloom-memory-auditor, browsing-retry-auditor and dead-end-escape-route)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) with larger synthetic exports (1,700–3,000 crashes); the solver (verifiers/crashes.py, contract.py) gains three questions for 006–008 (freeway with the highest injury share among weekend night crashes, people hurt in a filtered set, a median)
- Review points it touches: Decision (revise: rebuild on real public crash records such as TxDOT CRIS): not addressed; the new exports are synthetic as well. Verifier: three new question kinds in the solver; the 10-case check passes on the merged branch
- Your update:

### PR #76 (howardlinn, cl330): Harness pi-already-tried, gpt-oss-120b model, and report (cc365, cl330)

- Merged: yes: its task changes are those of #75; its own part is the pi variant harnesses/pi-already-tried and reports/cc365; benchmark/config.yaml and run.py keep the openai/gpt-oss-120b entry already on the branch
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) with larger synthetic exports (1,700–3,000 crashes); the solver (verifiers/crashes.py, contract.py) gains three questions for 006–008 (freeway with the highest injury share among weekend night crashes, people hurt in a filtered set, a median)
- Review points it touches: Decision (revise: rebuild on real public crash records such as TxDOT CRIS): not addressed; the new exports are synthetic as well. Verifier: three new question kinds in the solver; the 10-case check passes on the merged branch
- Your update:
