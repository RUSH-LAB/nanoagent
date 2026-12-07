---
name: revenue-growth
description: Work out a company's year-over-year revenue growth as of a date from its filings, using restated (amended) figures published by then, normalizing thousands and millions.
---

# Revenue growth from filings

You get the filings as `filings.csv`, one row per filing: `source_id` (its accession number), `company`, `fiscal_year`, `published_date`, `filing_kind` (`original` or `amended`), `value`, `currency` and `unit_scale` (`units`, `thousand` or `million`). The person names a company, an earlier and a later fiscal year, and the date to work as of.

## Picking a filing for each year

- Only filings published on or before the as-of date count; one published after it is ignored, as if it did not exist yet.
- For each of the two years, take that company's filing for that year with the latest published date among those. A restatement replaces the original only because it was published later.
- The earlier year is always the base and the later year the comparison.

## Missing evidence

If either year has no filing by the as-of date, or the two chosen filings are in different currencies, the growth cannot be worked out: the status is `missing_evidence`.

## Normalizing

Turn each chosen value into plain currency units: `thousand` times 1,000, `million` times 1,000,000, `units` as is. Work in exact decimals.

## Growth

- If the earlier normalized revenue is zero or negative, the base is undefined: the status is `undefined_base` and there is no growth figure.
- Otherwise growth = (later − earlier) / earlier × 100, in percent, rounded to 2 decimals with halves rounded away from zero (1.245 gives 1.25, −1.245 gives −1.25). The status is `calculated`. A zero or negative later revenue is still calculated.

## Output format

End your reply with `<answer>` on a line of its own, then these lines, then `</answer>` on a line of its own:

```
Status: calculated
Earlier: 0001234567-24-000311 48250000
Later: 0001234567-25-000087 53075000
Currency: USD
Growth: 10.00%
```

`Earlier:` and `Later:` give the chosen filing's source id and its normalized revenue as a plain number in currency units (no separators). `Growth:` has exactly 2 decimals and a `%`. For `undefined_base` leave out the `Growth:` line; for `missing_evidence` the block holds only `Status: missing_evidence`.
