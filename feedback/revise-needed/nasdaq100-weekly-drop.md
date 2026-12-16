# [ ] nasdaq100-weekly-drop

**Decision: Revise. The question is realistic (which Nasdaq-100 stocks fell 5% or more over the past week, as of a given moment), but an investor asking it would not first download Nasdaq's member spreadsheet and about 100 price exports into a folder, so the prompts are too technical. Have the investor ask only the question and the agent fetch Nasdaq's member list and the price histories itself; keep the traps (the week as of a moment, holidays and early closes, not adjusting already-restated prices for a split). Past prices are restated after any later split, so the checker's saved copy must be refreshed or the cases chosen so later splits do not change them**

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, stock prices

Difficulty: TBA
  - Reason: TBA

Skill summary: It finds which Nasdaq-100 stocks fell by at least five percent over the past week as of a given moment, using the index's member list and each stock's downloaded price history

Background (non-technical general description): The Nasdaq-100 is an index of 100 of the largest non-financial companies listed on the Nasdaq stock exchange, and Nasdaq publishes its member list and each stock's historical prices. An investor or analyst might want to know which members lost a notable share of their value over the past week. Corporate events such as stock splits change share prices without changing a company's value, so they have to be handled with care

## [ ] Task prompt

- Example: Here's the Nasdaq-100 data for the week ending Friday, October 16, 2026. Which stocks dropped 5% or more that week, and by how much?
- Natural or too structured: Too structured
  - Reason: An investor would not download Nasdaq's member spreadsheet and about 100 price exports before asking the question

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on Nasdaq's own file formats (the SODWeightings member list and nasdaq.com price exports) and on the team's rule for what counts as a week
    - Why bundle: Anyone who follows the Nasdaq-100 can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any as of moment and any week, not just this prompt
- Reasonable: No
  - Reason: The question is real, but the folder of Nasdaq files attached to it is not
- Why this specific skill: The session close times, the exact seven day window and the rule not to adjust for splits are defined only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent would not know the week rules or that the exports are already split adjusted, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the stocks and changes the prompt asks for. The expected lines are computed by weekly_drops() in verifiers/weekly_drop.py from each case's member file and price exports, with the moment typed in from the prompt (for cases 001 and 005 a moment after the Friday close and before the next open). Every format rule it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the full list of symbols and changes in order, so a missing or extra stock fails
- Corner cases: Whitespace inside a line is collapsed so SYM  -5.00% passes; otherwise none found

Feedback from human on verifiers:

TBA
