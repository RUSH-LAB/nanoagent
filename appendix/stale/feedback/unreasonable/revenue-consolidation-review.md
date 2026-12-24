# [ ] revenue-consolidation-review

**Decision: Drop. An arithmetic drill over a real 10-K table: the skill is the same generic text in all four sibling tasks (eps-dilution-review, lease-liability-reconciliation, revenue-consolidation-review, tax-bridge-review) and states no rule of its own, so following it changes no answer, and each case is one or two operations on cells the prompt names, with files reused across cases.**

Author: ce52 (ce52-rice), PR #87
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction and arithmetic, financial reporting

Difficulty: Easy
  - Reason: Each case is one small table (6-36 rows) and one or two operations; 001, 002, 004 and 009 ask to "reconcile" but the answer is already a printed row or the total column (16,107; 1,722; 211; 135). The harder ones are a sign (008: -3,219), a percentage (005: 0.44, 006: 42.05, 010: 17.21) or a year-over-year change of an elimination (007: 99)

Skill summary: Given one revenue table from a company's annual report (by segment, product or source), it answers one question that combines amounts from it, such as how much of a segment's sales came from other segments, reading parentheses as negative and dashes as zero, and ends with the number rounded to two decimals in an answer block

Background (non-technical general description): Large companies report their sales split by business unit and by kind of revenue. Sales between the company's own units are removed ("eliminated") so the company total is not counted twice. Analysts check that the pieces add up to the total and compute shares and changes from these tables

## [ ] Task prompt

- Example: For Construction Industries in 2024, what percentage of segment sales came from other segments? (005, with caterpillar-filing.csv)
- Natural or too structured: Too structured
  - Reason: Each prompt is one terse sentence with no context or reason for asking, and some use jargon no one would type (001 "how much affiliate fee revenue survived consolidation", 009 "how far above revenue from customer contracts was total segment revenue in the disclosed units"). The attached files are CSVs with snake_case row names (`retail_and_wholesale_sales_of_merchandise_food_and_beverage`), not text copied from a 10-K

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: It applies to any company's revenue table
- Unique and specific to the task prompt: No
  - Reason: Apart from the title, the body (`skill/revenue-consolidation-review/SKILL.md:8-12`) is identical to the SKILL.md of eps-dilution-review, lease-liability-reconciliation and tax-bridge-review; it says nothing about segments, intersegment sales or eliminations
- Reasonable: Yes
  - Reason: Reconciling segment revenue to the consolidated total is routine analyst work
- Why this specific skill: It states only generic conventions (parentheses negative, dash zero, later minus earlier, round to hundredths) and the answer block
- Could other common skills do it: Yes
  - Reason: Any model reads these conventions from the table itself; no rule in the skill changes a case's answer except the answer format and the sign of a change

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier_0NN.py computes the expected value from its case's own CSV with `filing.read_cells` (e.g. 005: `100*cell(0, 6)/cell(0, 7)`), rounds half up to two decimals, and `grade` compares the last <answer> block numerically. Hand-checked: 001 16107, 002 1722, 003 2349, 004 211, 005 0.44, 006 42.05, 007 99, 008 -3219, 009 135, 010 17.21
- Too vague, what it would miss: Not too vague; exact match at two decimals
- Corner cases: The answer must be a bare number: a % sign (005, 006, 010), a $ sign or a negative in parentheses "(3,219)" (008) is marked wrong, which the skill's "numeric value alone" covers. A model that does not round ("0.436") fails. Rows are addressed by index, so the verifier breaks silently if a file is edited

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #87 (ce52-rice, ce52): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: new task: skill revenue-consolidation-review, env/, solver verifiers/filing.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py
- Review points it touches: All fields are new. Task prompt: short analyst questions over one attached filing CSV each. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 use real FY2024 10-K revenue tables (Disney 91,361; Meta 164,501; Tesla 97,690; Alphabet 350,018; Caterpillar 64,809; Amazon 637,959; Apple 391,035; Boeing BCA 22,861). 007 reuses 001's Disney file and 010 reuses 004's Alphabet file byte for byte. 001, 002, 004 and 009 are weak: the answer is a printed cell (affiliate_fees total 16,107; other_revenue 1,722; hedging_gains 211; intersegment_revenues 135), so the "reconcile" wording tests nothing. 005, 007, 008 and 010 do need a computation.
- New problems: the SKILL.md body is a template shared with three other tasks from the same PR (`tasks/{eps-dilution-review,lease-liability-reconciliation,tax-bridge-review}/skill/*/SKILL.md`), and `verifiers/filing.py` is identical across them; the skill carries no revenue-consolidation knowledge. Prompts are one-line, jargon-heavy and context-free (`use-cases/001.json`, `009.json`). `./run.sh check task=revenue-consolidation-review` reports only the expected "exactly 001.json ... 005.json" problem.
- **Suggested decision: revise-needed** — move from new to revise-needed: verifiers are sound and data is real, but the skill should state task-specific rules (e.g. which column is external vs total, applying eliminations) that change answers, the four single-cell cases should be replaced, and prompts should read like real chat with context.
