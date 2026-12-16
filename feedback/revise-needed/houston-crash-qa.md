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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Revise: rebuild on real public crash records (e.g. TxDOT CRIS) | Still holds: all ten exports are still generated in the same 10-column format, none taken from a real crash extract |
| Task prompt | Natural ("Which road had the most serious crashes?") | Still natural: "We're putting together the case for more weekend night patrols. Using the attached export for all of 2025, on which freeway is a weekend crash at night most likely to injure someone?" (006) reads like a real request |
| Skills | Column list, word meanings (serious, injury crash, weekend, rates as shares, median), rounding and tie format | Unchanged since 5e473e8e4; the new cases use only meanings it already states (night is `lighting`, shares not counts, even-count median) |
| Verifier | Answer computed by `crashes._answer` from the case's CSV, compared by ask.py | Same, still from each case's own CSV; three new solver branches (crashes.py:99-115) implement only rules the skill states |
| Use cases | 001-005 | 001-010. 006-010 are larger (1,700-3,000 rows) but reuse the same question kinds as 001-005: 006 is 002's share question narrowed to weekend nights, 007 is 005's injury sum narrowed to BW-8 fog, 008 is 004's median on another column, 009 is the solver's existing I10_INJURY_WEEKDAY. All ten share one generator: same columns, roads, three weathers, sequential crash IDs |
| Difficulty | TBA | Mostly filter-and-count; harder parts are the share in 006 (BW-8 18/33 vs I-610 and US-59 at 1/2), the serious-includes-fatal median in 008 (2.5 vs 3 for serious only) and ties in 003 and 009 |

- Open points from the staff review:
  - Generated data, not real records: still open; 006-010 are generated as well (files/006-010/*.csv, same header and value sets as 001-005).
  - A percent sign fails a number: still open, by design (ask.py:37-38; the skill forbids the sign).
  - Category answers compared case-insensitively although the skill asks for the export's spelling: still open (ask.py:40-41).
  - Python's round is bankers' style at exact halves: still open (ask.py:21); no current answer falls on a half at the third decimal (004 is 12.5, 008 is 2.5).
- New problems:
  - 010's answer is 0 (crashes.py:81-84). BW-8 has no fatal fog crash day or night, so dropping the night filter still gives 0; only dropping the road filter (3) or counting serious as fatal (1) changes it. A weak case.
  - Near duplicates: 007 repeats 005's question (injuries summed over crashes with 3+ vehicles) with two added filters, and 008 repeats 004's median; they test the same rules again.
  - `./run.sh check task=houston-crash-qa` fails only on the expected "exactly 001.json ... 005.json" line.
- **Suggested decision: revise-needed** — the staff review's main point (rebuild on real crash records such as TxDOT CRIS) is not addressed by the PRs; the new cases also add a zero-answer case (010) and two repeats of existing question kinds (007, 008).
