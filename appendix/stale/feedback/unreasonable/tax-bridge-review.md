# [ ] tax-bridge-review

**Decision: Drop. An arithmetic drill over a real 10-K table: the skill is the same generic text in all four sibling tasks (eps-dilution-review, lease-liability-reconciliation, revenue-consolidation-review, tax-bridge-review) and states no rule of its own, so following it changes no answer, and each case is one or two operations on cells the prompt names, with files reused across cases.**

Author: ce52 (PR #87 by ce52-rice; the PR title also names hw105)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, financial reporting (income tax rate reconciliation)

Difficulty: Easy
  - Reason: Each case reads one to seven cells from a 10-row table and adds or subtracts them; the only traps are signs in parentheses, a ×100 for basis points (004, 009) and the dollar-millions column (003, 005, 008). Case 010's answer (21.3) is the 2023 effective rate printed in the last row

Skill summary: Answers an analyst's question about a company's statutory-to-effective tax rate reconciliation: a rate gap, a what-if without one item, or a change between years, as one number

Background (non-technical general description): A company's annual report has a table that explains why the tax it actually paid differs from the 21% federal rate: state taxes add a bit, research credits and stock awards take some off, and so on, down to the effective rate. Analysts read this table to see what drives the rate and how it would look without a one-off item

## [ ] Task prompt

- Example: What would the 2024 effective rate have been without GILTI, holding every other bridge item fixed? Give percent. (case 002, with gs-filing.csv attached)
- Natural or too structured: Too structured
  - Reason: The prompts are one-line exam questions with orders like "Give percent." or "Give the positive gap.", and none names the company or the attached file. The CSVs are not as a person would have them: every heading is lowercased and snake_cased (`u.s._federal_statutory_income_tax_rate`), like a preprocessed QA dataset

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any analyst reading a filing's tax table could use it alongside other filing skills
- Unique and specific to the task prompt: No
  - Reason: Below its title the skill is word for word the one in eps-dilution-review, lease-liability-reconciliation and the other PR #87 tasks (`tasks/tax-bridge-review/skill/tax-bridge-review/SKILL.md:8`); nothing in it is about tax reconciliations
- Reasonable: Partly
  - Reason: Its rules (parentheses are negative, a dash is zero, later minus earlier, keep the table's units, round half away from zero) are correct but generic, and no case needs a rule a model would skip without it
- Why this specific skill: It fixes the sign convention and the one-number answer format for questions on a tax rate bridge
- Could other common skills do it: Yes
  - Reason: Any spreadsheet or table-reading skill covers it; financial-filing-fact-retriever (done) already picks figures from filings

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier computes the expected value from the case's own CSV cells with Decimal (`verifiers/filing.py`), rounds half up (away from zero) to cents, and compares the last <answer> block exactly, which accepts 9.2, 9.20 and thousands separators as the skill says
- Too vague, what it would miss: Not vague; one exact number. An answer with a unit ("19.6%", "220 bps") fails, which the skill's "numeric value alone" covers
- Corner cases: 008 asks for "the signed difference between actual provision and computed expected federal tax" and expects actual − expected = -7144; the skill's "later minus earlier" does not settle this order, so +7144 is a defensible reading that fails. 006 expects -0.10 for "how much of the movement remains", a negative remainder. Cell positions are hard-coded row/column indexes, so they depend on the CSV layout staying as is

Feedback from human on verifiers:

## Updates from student PRs

### PR #87 (ce52-rice, ce52): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: new task: skill tax-bridge-review, env/, solver verifiers/filing.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py
- Review points it touches: All fields are new. Task prompt: short analyst questions over one attached filing CSV each. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, but 006-010 reuse the same five filings as 001-005 byte for byte (006=002 Goldman Sachs, 007=001 Meta, 008=003 Apple, 009=004 Microsoft, 010=005 Caterpillar), so the new cases differ only in the question. Figures match the companies' 10-Ks where checked (Apple provision $29,749M / 24.1%, Microsoft 18.2% / 19.0% / 13.1%, Caterpillar $2,629M / 19.7%). Expected answers: 9.20, 19.60, 19503.00, 220.00, 469.00, -0.10, 18.10, -7144.00, 390.00, 21.30. Weak cases: 001 (21.0 − 11.8 from two printed cells) and 010 (adding up the 2023 column gives 21.3, the effective rate already printed in the table's last row). 007 (put the 2022 share-compensation item back) and 006 (rate change net of the state-tax change) are the only multi-step ones.
- New problems: (1) The skill and `verifiers/filing.py` are identical across the five PR #87 finance tasks; only the title changes, so this is a templated family, not a skill written for the task. (2) The prompts do not say what company or file they are about, and the CSVs have lowercased snake_case headings, so the task fails the real-chat test. (3) 008's sign order is not stated in the skill (see Corner cases). `./run.sh check task=tax-bridge-review` reports only the expected "exactly 001.json ... 005.json" line.
- **Suggested decision: revise-needed** — move from new to revise-needed: rewrite the prompts as an analyst would ask them about a named company's filing, keep the original table headings, give the skill tax-bridge-specific rules a case depends on, and use a different filing or year for 006-010, replacing 010 and 001.
