# [ ] lease-liability-reconciliation

**Decision: Drop. An arithmetic drill over a real 10-K table: the skill is the same generic text in all four sibling tasks (eps-dilution-review, lease-liability-reconciliation, revenue-consolidation-review, tax-bridge-review) and states no rule of its own, so following it changes no answer, and each case is one or two operations on cells the prompt names, with files reused across cases.**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, lease accounting

Difficulty: Easy
  - Reason: Each case is one subtraction, sum or ratio of one to four cells from a small table (11 to 27 rows); the only places to slip are the sign of a change and picking the right column or schedule date

Skill summary: Companies disclose a table of the lease payments they still owe year by year, the interest part that is removed, and the resulting liability on the balance sheet. The analyst asks for one number from that table: a total, a change between two dates, or a share, and the skill fixes the reading conventions (parentheses are negative, a dash is zero, a change is later minus earlier, round to cents)

Background (non-technical general description): A company that rents offices, stores or equipment for many years must show the future rent it owes as a debt. Its annual report has a table: the rent due each coming year, the total, minus the "interest" part (because money paid later is worth less today), giving the debt shown on the balance sheet, split into the part due within a year and the rest. Analysts read these tables to check the numbers add up or to compare years. The task uses the real tables from Apple's, Meta's and Goldman Sachs's 2024 annual reports

## [ ] Task prompt

- Example: What percentage of all undiscounted Apple lease payments falls after 2029? (004, with apple-filing.csv attached)
- Natural or too structured: Too structured
  - Reason: The prompts are short textbook questions in accounting terms ("Rebuild the combined current lease liability at year end from the operating and financing portions", 002) and some add answer-form hints that point at the trap ("Give a positive percentage", 006; "Give the signed revision", 009; "Give the positive omitted amount", 007). 007 ("How much interest would be missed by discounting only the operating portfolio when reconciling all leases?") is a contrived way to ask for the finance-lease imputed interest. 001 says "Answer in millions" though the table is already in millions

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any analyst reading lease footnotes could use it alongside other filing skills
- Unique and specific to the task prompt: No
  - Reason: It applies to any lease maturity table
- Reasonable: Partly
  - Reason: The conventions are correct, but they are generic reading rules (parentheses negative, dash zero, later minus earlier, full precision) that any model already follows; nothing lease-specific is stated
- Why this specific skill: It fixes the answer format (one number to the hundredth, halves away from zero) and the sign of a change; the rest is common knowledge
- Could other common skills do it: Yes
  - Reason: A general financial-statement reading skill covers all of it; the skill adds no lease rule (for example how current and noncurrent split, or which schedule date to use when a filing shows two)

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier_NNN.py reads its case's own CSV with filing.read_cells and computes the expected value from named cells (e.g. 004: 100 × thereafter total / total undiscounted = 6,400/14,790 = 43.27); nothing is pasted. filing.grade takes the last <answer> block of the last assistant message and compares it as a Decimal, so 896, 896.00 and 3,778 all pass
- Too vague, what it would miss: Not too vague: the one number must match to the cent. It is strict on form: "43.27%", "$896" or "(170)" fail the regex in filing.py:28, which the skill covers with "the requested numeric value alone" but does not say that a negative must use a minus sign
- Corner cases: 003 (-170.00) and 009 (-30.00) need the minus sign from "later minus earlier"; no case lands on a rounding half, so the halves-away-from-zero rule is never exercised (filing.display uses ROUND_HALF_UP, which on Decimal is away from zero, matching the skill)

Feedback from human on verifiers:

## Updates from student PRs

### PR #87 (ce52-rice, ce52): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: new task: skill lease-liability-reconciliation, env/, solver verifiers/filing.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py
- Review points it touches: All fields are new. Task prompt: short analyst questions over one attached filing CSV each. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 use only three files, each copied unchanged into 3-4 cases (files/001, 004, 007, 010 are byte-identical apple-filing.csv; 002, 005, 008 the same meta-filing.csv; 003, 006, 009 the same gs-filing.csv). The data are real (Apple FY2024, Meta and Goldman Sachs 2024 lease tables). Expected answers computed by the verifiers: 001 896, 002 2,018, 003 -170, 004 43.27, 005 715, 006 22.57, 007 376, 008 89.28, 009 -30, 010 3,778; all check out by hand against the tables. 006-010 differ from 001-005 only in which cells are combined; none adds a new rule. Weakest: 007 asks for the same finance-lease imputed interest (376) that 001 subtracts, phrased as a contrived "interest missed" question; 010 is a plain four-cell sum.
- New problems: Every case is one to four cell lookups with no rule the obvious answer skips, so the task tests table reading, not instruction following. Answer-form hints in 006, 007 and 009 give away the sign. `./run.sh check task=lease-liability-reconciliation` reports only the expected "exactly 001.json ... 005.json" problem.
- **Suggested decision: revise-needed** — move from new to revise-needed: keep the real lease tables and the code-computed verifiers, but use more filings (one per case), write the prompts as a real analyst would ask with no answer-form hints, and add skill rules that matter (e.g. which schedule date or lease type to use) with cases where skipping a rule changes the answer.
