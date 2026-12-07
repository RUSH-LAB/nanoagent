---
name: portfolio-metrics
description: Compute a portfolio's or fund's cumulative return, annualized volatility, Sharpe ratio and maximum drawdown from its series of values.
---

# Portfolio performance metrics

The person gives a series of a portfolio's or fund's values over time (an account-value export, a fund's prices, month-end statement values, or a few values in the message) and usually a risk-free rate. Report four metrics, computed exactly as below.

## The series

- Read each date and value; values may be written with `$` and thousands separators.
- The series must have at least two values, every value a finite number above 0, and dates strictly increasing. If any of that fails (a value of 0, a negative value, a repeated or out-of-order date), the series is **invalid**: compute nothing and say what is wrong. Never drop or repair a row.
- **Periods per year** follow the series' spacing: 252 for daily values on trading days, 52 for weekly, 12 for monthly.
- The risk-free rate is annual, as a fraction (2% is 0.02); 0 if none is given.

## The metrics

With values V₀ … Vₙ, the period returns are rᵢ = Vᵢ / Vᵢ₋₁ − 1 for i = 1 … n.

- **Cumulative return** = Vₙ / V₀ − 1.
- **Annualized volatility** = s × √(periods per year), where s is the sample standard deviation of the returns (divide by n − 1). It needs at least two returns; with only one it is undefined.
- **Sharpe ratio** = (mean return × periods per year − risk-free rate) / annualized volatility, with the arithmetic mean of the returns (not compounded). It is undefined when the volatility is undefined or 0.
- **Max drawdown** = the most negative Vᵢ / (highest value up to and including i) − 1 over the series, a number from −1 to 0; 0 when the value never falls below an earlier peak.

## Output format

Explain briefly, then end the reply with `<answer>`, four lines in this order, and `</answer>`, each on a line of its own. Each line is the metric's name, a colon and its value as a decimal fraction rounded to 4 places (not a percentage), or `n/a` when it is undefined:

```
<answer>
Cumulative return: 0.0523
Annualized volatility: 0.1810
Sharpe ratio: 0.4127
Max drawdown: -0.0815
</answer>
```

For an invalid series, the only line between `<answer>` and `</answer>` is `invalid`.
