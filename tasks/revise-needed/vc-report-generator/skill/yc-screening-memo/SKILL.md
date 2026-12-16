---
name: yc-screening-memo
description: Give the facts of the fund's screening memo on a YC company, its competitors in the directory export, its risk score and the recommendation, as of a given year.
---

# The screening memo's facts for a YC company

An analyst attaches the YC directory export, a CSV with `Name`, `Batch` (`Winter 2012`, `Summer 2013`), `Location`, `Industries` and `Tagline`, and names a company and a year. Work only from the export.

## Industry and sub-industry

`Industries` lists a company's tags separated by `; `. The first is its **industry**. The second, if there is one, is its **sub-industry**. Tags can contain commas (`Travel, Leisure and Tourism`), so split only on the semicolons.

## Competitors

- A company with a sub-industry competes with every **other** company in the export that has the same sub-industry, whatever its industry.
- A company without a sub-industry competes with every other company that has the same industry and no sub-industry either.
- Sharing only the industry is not competition: DoorDash and Airbnb are both Consumer but are not competitors.

## The risk rubric

Count in points:

1. Start at **30**.
2. Add **10 per competitor**, counting at most 4.
3. Subtract **2 per year since the batch**: the given year minus the batch's year, counting at most 15 years. A Summer 2012 company as of 2026 is 14 years.
4. Add **10** if the company has no sub-industry.
5. Keep the total between 0 and 100.

The **risk score** is the points divided by 100, written with two decimals (34 points is `0.34`). The **recommendation** is `invest` under 35 points, `further diligence` from 35 to 54, and `pass` from 55.

## Output format

Explain briefly, then end the reply with `<answer>`, then `Competitors: ` followed by their names as the export spells them, separated by commas (or `none`), then `Risk score: 0.34`, then `Recommendation: invest`, then `</answer>`, each on a line of its own. For example, for Coinbase as of 2015:

```
<answer>
Competitors: Brex
Risk score: 0.34
Recommendation: invest
</answer>
```
