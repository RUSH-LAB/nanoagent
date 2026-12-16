# [ ] wash-sale-lot-auditor

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, tax trading

Difficulty: Medium
  - Reason: Shares must be matched one by one, oldest first: a buy-back that covers only some of the shares sold disallows only that part of the loss, the disallowed amount moves into the cost of the shares bought back and changes their later gain, and the 30-day window counts both before and after the sale (a buy exactly 30 days before counts, 31 days after does not)

Skill summary: Someone doing their own US taxes, or checking their broker's 1099, attaches their year of stock trades; for each sale it works out the gain or loss the IRS allows, because a loss cannot be claimed when the same stock is bought within 30 days before or after the sale (the wash sale rule): that part of the loss is added to the cost of the shares bought instead; for example, someone who bought 30 Rivian shares at $12.51 on February 2 and 10 more on February 12, then sold 20 at $9.57 on March 14, lost $58.80, but the 10 shares bought 30 days earlier replace half of them, so $29.40 is disallowed and only $29.40 counts, while a Roku loss of $470.40 on February 25 counts in full because the Roku buy-back came 31 days later, on March 28

Background (non-technical general description): In the US tax system, the wash sale rule stops investors from claiming a tax loss on shares they sell at a loss if they buy the same security again within a short window around the sale. The disallowed loss is instead added to the cost of the replacement shares. Investors and tax preparers work this out from brokerage trade histories when preparing a tax return. The rules are summarized in the skill

## [ ] Task prompt

- Example: Doing my 2026 taxes and my broker's 1099 doesn't look right to me. Attached is my trade history export for the year. Can you work out each sale's realized gain or loss after wash sales, how much loss was disallowed, and my total?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a brokerage trade history can use it, and it can work together with other tax skills
- Unique and specific to the task prompt: No
  - Reason: It works for any year of trades from any brokerage with this export format
- Reasonable: Yes
  - Reason: People need the realized gain and the disallowed loss for each sale to file their taxes
- Why this specific skill: It tracks every share and its basis, so the answer does not depend on how a broker adjusts
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each sale's realized result and disallowed loss, then the total. The expected lines are computed by audit() in wash.py from the case's CSV, and the line format is the one in the skill's Output format. Some prompts ask something different (case 005 asks how much loss can be used) but the answer still has to be the per-sale table
- Too vague, what it would miss: Not too vague; every sale's two amounts and the total are compared exactly
- Corner cases: Dollar signs and thousands commas are stripped before comparing (wash.py:check_answer), so "$1,000.00" is accepted though the skill says none; a zero written "-0.00" would be rejected

Feedback from human on verifiers:

TBA
