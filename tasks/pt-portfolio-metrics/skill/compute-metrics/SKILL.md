---
name: compute-metrics
description: Computes cumulative return, annualized volatility, Sharpe ratio, and maximum drawdown from a NAV series. Use when asked for portfolio performance metrics.
---

# Compute metrics

## Purpose
Compute four metrics from a portfolio NAV series: cumulative return, annualized volatility, Sharpe ratio, and maximum drawdown. Use when asked to report these metrics for a given NAV series.

## Input
You are given a series of date and NAV pairs, a risk-free annual rate, and the number of periods per year. A case identifier is also provided to copy into the result.

## Validity rules
The series is valid only if:
- it has at least 2 rows,
- every NAV is greater than 0,
- the dates strictly increase (each date is later than the previous one).

If any of these conditions fails, the status is `invalid-input` and every metric is null. Otherwise the status is `ok`.

## Daily returns
For each consecutive pair of rows, compute:
daily return = current NAV / previous NAV − 1.

## Metrics
- Cumulative return = last NAV / first NAV − 1.
- Maximum drawdown = the minimum over all days of (NAV / running peak NAV − 1), where the running peak is the highest NAV seen up to and including that day. This value is always 0 or negative.
- Mean daily return = arithmetic mean of the daily returns.
- Sample standard deviation of the daily returns uses the n−1 denominator.
- Annualized volatility = sample standard deviation × square root of the number of periods per year.
- Sharpe ratio = (mean daily return × number of periods per year − risk‑free annual rate) / annualized volatility.

## Undefined values
- If the series has fewer than two daily returns, the sample standard deviation is undefined. Then annualized volatility and Sharpe ratio are null.
- If the sample standard deviation is 0, annualized volatility is 0.0 and Sharpe ratio is null. Never report a Sharpe ratio of 0 when it is undefined.
- If annualized volatility is null or 0, Sharpe ratio is null.

## Rounding
Round each metric to 6 decimal places. Use null for any value that is undefined.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<one of main, flat, two-rows, bad-nav>",
  "status": "<one of ok, invalid-input>",
  "cumulative_return": <a number or null: last NAV / first NAV - 1, 6 decimals; null when status is invalid-input>,
  "annualized_volatility": <a number or null: daily_std x sqrt(periods_per_year), 6 decimals; null when there is no daily_std or status is invalid-input>,
  "sharpe_ratio": <a number or null: (mean_daily_return x periods_per_year - risk_free_annual) / annualized_volatility, 6 decimals; null when the volatility is null or 0, or status is invalid-input>,
  "max_drawdown": <a number or null: the maximum drawdown, 6 decimals; null when status is invalid-input>
}
```

Its fields:

- `case` (one of `main`, `flat`, `two-rows`, `bad-nav`): The case this report is for, copied from the task
- `status` (one of `ok`, `invalid-input`): ok, or invalid-input when the series breaks the input rules
- `cumulative_return` (number or null): last NAV / first NAV - 1, 6 decimals; null when status is invalid-input
- `annualized_volatility` (number or null): daily_std x sqrt(periods_per_year), 6 decimals; null when there is no daily_std or status is invalid-input
- `sharpe_ratio` (number or null): (mean_daily_return x periods_per_year - risk_free_annual) / annualized_volatility, 6 decimals; null when the volatility is null or 0, or status is invalid-input
- `max_drawdown` (number or null): The maximum drawdown, 0 or negative, 6 decimals; null when status is invalid-input
