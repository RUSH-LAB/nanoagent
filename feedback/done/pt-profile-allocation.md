# [ ] pt-profile-allocation

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, portfolio allocation

Difficulty: Easy
  - Reason: Fill the best scores first up to each limit; the traps are an industry that is already full (skip to the next stock in another industry), stocks scored 0 or below that must not be bought, and cash ending above the minimum when the limits stop the fill early

Skill summary: An investor or adviser has a list of stocks, each scored by their stock-picking model, and the client's limits (such as at most 20% in one stock, at most 40% in one industry and at least 10% in cash); it decides how much of the portfolio to put in each stock so the best-scored stocks get as much as the limits allow, fills the best scores first, skips stocks scored 0 or below, and keeps the rest in cash

Background (non-technical general description): Investors often have a risk profile that caps how much may go into one stock or one sector and requires a minimum cash reserve. Portfolio managers who rank stocks with a scoring model must turn those scores into actual portfolio weights that respect such caps. The rules are summarized in the skill.

## [ ] Task prompt

- Example: This week's screen from my scoring model is attached. My own account runs on what I call the moderate profile: no one stock gets past a fifth of the portfolio, no sector goes over 40%, and I always keep at least a tenth in cash. Within that, what allocation gets the highest total score?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any adviser or investor with a scored screen and limits can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any screen and any set of limits
- Reasonable: Yes
  - Reason: Advisers really turn a model's scores into weights that obey the client's policy
- Why this specific skill: It fills the best scores first under three nested caps and keeps the leftover as cash
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for, an allocation with the highest total score; the optimum is computed by rules.py from the screen and limits, and it accepts any allocation that meets every cap and reaches that score, which suits ties; the TICKER: N% and Cash lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks every cap, the sum of 100% and the total score against the optimum with a 1e-6 tolerance, so a partial fill or a held negative score fails
- Corner cases: Ties between equal scores are accepted in any split, which is right. A line such as "XYZ: 0%" is rejected although harmless, and weights rounded to a few decimals could break a cap or the optimum by more than 1e-6; the five cases use round limits so this does not show. Matching of tickers is case-sensitive

Feedback from human on verifiers:

TBA
