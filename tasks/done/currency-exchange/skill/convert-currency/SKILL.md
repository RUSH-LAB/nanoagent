---
name: convert-currency
description: Convert an amount between currencies at the European Central Bank's euro reference rates of a past date, looked up from the ECB.
---

# Convert at the ECB reference rates

Someone asks what an amount in one currency was worth in another on a past date, at the European Central Bank's euro foreign exchange reference rates. Look the rates up from the ECB itself: the full history since 1999 is at `https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip` (a zipped CSV, one row per publication day, one column per currency), and the ECB data API at `https://data-api.ecb.europa.eu` serves the same series (`EXR`, daily, against the euro). Never use another source's rates.

## The rules

- **Rates are per euro.** Each rate is how many units of a currency one euro buys; the euro's own rate is 1.
- **Which day.** The ECB publishes rates only on its working days, not at weekends or on its holidays (such as Christmas or Good Friday). Use the rates of the date asked for if they were published that day; otherwise use the latest publication day **before** it, never a later one.
- **Missing rates.** If either currency has no rate on that publication day (the ECB stopped or suspended some currencies), there is no conversion. Do not reach back to an older rate.
- **The arithmetic.** The amount × the target currency's rate ÷ the source currency's rate, computed exactly, then rounded half up to two decimal places (0.005 goes up), whatever the currency.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then `Rate date: ` and the publication day used (`YYYY-MM-DD`), then `Converted: `, the converted amount with exactly two decimals and no thousands separators, a space and the target currency's ISO code (for example `Converted: 1234.50 USD`), then `</answer>` on a line of its own. If there is no conversion, put the single line `No rate` between `<answer>` and `</answer>` instead.
