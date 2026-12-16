# [ ] eps-dilution-review

**Decision (suggested by AI): revise-needed. The data are real 10-K EPS tables, and the answers are computed by code from them, but the skill is the same generic text as three other tasks from this PR (tax-bridge-review, lease-liability-reconciliation, revenue-consolidation-review) and states no EPS rule, so no case tests following the skill: each one is a one- or two-step calculation the prompt spells out. Give the skill real EPS rules (for example antidilutive awards and loss years, the two-class split, share scales in thousands) and cases whose obvious answer skips one, and give the four cases that reuse 001-004's files their own filings**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: calculation, earnings per share from company filings

Difficulty: Easy
  - Reason: Each case reads two to four numbers from a 4-12 row table and does one or two divisions or subtractions; the prompt names the inputs ("using net income and the basic count plus dilutive awards"). The only traps are Apple's shares in thousands against income in millions (001, 010) and Ford's loss in parentheses (002)

Skill summary: A company reports its profit per share twice: once over the shares that exist (basic) and once as if every stock award and option had turned into shares (diluted). The analyst takes the company's own table of these figures and rebuilds or checks one number from it, such as the diluted figure, how much extra the awards add, or the gap between basic and diluted

Background (non-technical general description): Public companies must report earnings per share, the profit divided by the number of shares, in their yearly report. Because employees hold stock awards and options that can become shares later, the company also reports a "diluted" figure that counts those too, and leaves out options that would make the figure look better. Investors and auditors recompute these figures from the table in the report to check them and to see how much the awards water down each share

## [ ] Task prompt

- Example: Reconstruct fiscal 2024 diluted earnings per share using net income and the basic count plus dilutive awards. Watch the income and share scales.
- Natural or too structured: Too structured
  - Reason: The prompts are one-line exercise questions that name the exact rows to combine and often the trap ("Watch the income and share scales", "Use the unrounded quotients", "rounded only at the end"); 004 asks for a number that is wrong on purpose ("A reviewer added even the excluded antidilutive options ... What inflated denominator"). The attached CSVs have machine-made row labels such as `basic_eps:_numerator_distributed_earnings`, not a table a person would export

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any equity analyst or auditor checking a filing could use it, alongside other filing-analysis skills
- Unique and specific to the task prompt: No
  - Reason: Apart from its title, SKILL.md is word for word the same as tax-bridge-review, lease-liability-reconciliation and revenue-consolidation-review: read the heading, parentheses are negative, a dash is zero, later minus earlier, and the answer format
- Reasonable: Yes
  - Reason: The conventions are correct, but nothing in it is about EPS
- Why this specific skill: Only the answer format (one number, two decimals, halves away from zero) is needed to pass; every convention it states is what a model does by default
- Could other common skills do it: Yes
  - Reason: Any generic "read a financial table" skill with the same answer format would do, which is what the three sibling tasks already have

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier_NNN.py reads its case's CSV with filing.py read_cells and computes the expected value from the cells (e.g. 001: 1000*net income/(basic + dilutive awards) = 6.08), not pasted; grade compares the last <answer> block as a Decimal, so 6.080 and thousands separators are accepted as the skill says. Expected: 6.08, -0.49, 91.87, 256.80, 6.00, 1.47, 0.02, 1.58, 25.00, 917.72
- Too vague, what it would miss: Not too vague; the one number must equal the expected value exactly. The work outside the answer block is not checked, which the skill allows
- Corner cases: Cells are addressed by row and column index (cell(6, 1)), so a reordered file would silently change the answer; the files are fixed, so this does not matter now. A percent sign or "cents" inside the answer fails the regex (003, 005, 006, 008), which follows the skill's "numeric value alone". ROUND_HALF_UP on Decimal rounds away from zero, as the skill says; 002 (-0.4935) is not a tie

Feedback from human on verifiers:

## Updates from student PRs

### PR #87 (ce52-rice, ce52): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: new task: skill eps-dilution-review, env/, solver verifiers/filing.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py
- Review points it touches: All fields are new. Task prompt: short analyst questions over one attached filing CSV each. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 over real 10-K EPS tables (Apple, Ford, Meta, FedEx, Microsoft, Goldman Sachs; e.g. Apple FY2024 net income $93,736M, 15,408,095K diluted shares). 006-010 add new questions (RSU dilution %, rounded-input EPS error, basic-minus-diluted in cents, RSU part of a share change, three-year share decline) but four of them reuse 001-004's files byte for byte (010=001 Apple, 008=002 Ford, 009=003 Meta, 007=004 FedEx); only 006 brings a new filing. Weakest: 009 (80 - 55 = 25 read off one row) and 005 (11.86 - 11.80); 004 computes a deliberately wrong denominator.
- New problems: the skill body is shared verbatim with three sibling tasks and states no EPS rule, so no case's answer depends on following it (see Decision). `./run.sh check task=eps-dilution-review` reports only the expected "exactly 001.json ... 005.json" problem; the expected values above were computed by importing each verifier.
- **Suggested decision: revise-needed** — move from new to revise-needed: real data and code-computed answers, but a generic skill, spelled-out prompts and reused files make it an arithmetic drill rather than a test of following an EPS skill.
