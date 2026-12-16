# [ ] pt-portfolio-metrics

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, portfolio performance

Difficulty: Easy
  - Reason: Standard formulas on the person's own value history; the traps are the usual conventions (the sample standard deviation, 252 trading days, 52 weeks or 12 months a year by the spacing, the simple average return in the Sharpe ratio) and the edge cases: a fund that never moves has no Sharpe ratio, two values give no volatility, and a $0.00 value makes the history invalid

Skill summary: An investor downloads their account's value history from their broker (or keeps month-end values from statements) and asks how it has done; it works out the four standard measures: the total gain or loss, how much the value swings in a year (volatility), the return earned for that risk above a safe rate (the Sharpe ratio) and the worst fall from a high point (max drawdown); for example, an account that went from $47,599.95 over about three months lost 3.52% in total, with 12.95% volatility, a Sharpe ratio of -1.27 and a worst fall of 7.76%

Background (non-technical general description): Investors, advisers and fund analysts summarize how a portfolio or fund performed with standard measures: total return, volatility (how much the value swings), the Sharpe ratio (return earned per unit of risk, above a risk-free rate such as a government bill) and maximum drawdown (the worst peak-to-trough fall). They get the underlying values from broker or fund exports

## [ ] Task prompt

- Example: I downloaded my account history from my broker, it's attached. Can you work out how my portfolio has done over this stretch? Cumulative return, annualized volatility, Sharpe ratio and max drawdown. Use 2% for the risk-free rate.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with an account or fund history can use it, and it can work together with other skills such as reporting or comparison
- Unique and specific to the task prompt: No
  - Reason: It works for any value series and risk-free rate
- Reasonable: Yes
  - Reason: People really want these four numbers for their account or fund
- Why this specific skill: It fixes the conventions: sample standard deviation, arithmetic mean for Sharpe, periods per year, and refusing a bad series
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the four metrics the prompts ask for, the expected values are computed by rules.py from each case's series, and the 4-decimal fraction, n/a and invalid forms are in the skill's Output format
- Too vague, what it would miss: Not too vague for the metrics, but it accepts any value within half a unit of the 4th decimal of the exact one, so a value that rounds differently in the last digit can pass
- Corner cases: The flat fund of case 002 gives volatility 0.0000 and a Sharpe of n/a, and the two-value account of case 003 gives n/a for both, and the series with a $0.00 value in case 004 must answer invalid; all agree with the skill. A percentage such as 5.23 instead of 0.0523 is rejected; n/a and invalid are matched without case

Feedback from human on verifiers:

TBA
