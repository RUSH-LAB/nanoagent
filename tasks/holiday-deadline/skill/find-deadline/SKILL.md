---
name: find-deadline
description: Find the date that falls N business days after a start date in a country or one of its regions, skipping weekends and the public holidays that apply there, using the Nager.Date holiday API.
---

# Find a business-day deadline

## The holidays

Look the holidays up in the Nager.Date public holidays API: `https://date.nager.at/api/v3/PublicHolidays/<year>/<country>`, with the country's two-letter code (`US`, `GB`, `DE`, `CH`, `FR`, `CA`, `AU`, `NZ`, ...). It returns a JSON list; each holiday has a `date`, a `name`, `global` (true when it is nationwide), `counties` (the region codes it applies in, such as `DE-BY`, `GB-SCT`, `CH-UR` or `US-TX`, or null) and `types` (`Public`, `Bank`, `School`, `Authorities`, `Optional`, `Observance`). Fetch the start's year, and the next year too when the count could run past New Year.

The region is where the deadline runs: a city or state names it (Munich is in Bavaria, `DE-BY`; Edinburgh in Scotland, `GB-SCT`). With no region, the country as a whole.

## Which holidays apply

A holiday applies only when its `types` include `Public` **and** it is nationwide or its `counties` include the region. With no region, only nationwide public holidays apply.

- A holiday whose types are only `Bank`, `Optional`, `School`, `Authorities` or `Observance` does not apply, even when banks close or it is nationwide.
- A regional public holiday applies only in its regions.
- The same date can appear more than once (a nationwide bank entry and a regional public one): it applies if any entry for it applies.

## Counting

The start date itself never counts: begin with the day after it. A business day is a Monday to Friday that is not an applying holiday. Saturdays and Sundays never count, and a holiday on a weekend changes nothing. The deadline is the date of the Nth business day.

## Output format

End your reply with `<answer>`, then two lines, then `</answer>`, each on a line of its own:

```
<answer>
Deadline: <YYYY-MM-DD>
Holidays skipped: <the dates (YYYY-MM-DD) of the applying holidays that fell on a weekday between the start and the deadline, oldest first, separated by ", ", or none>
</answer>
```
