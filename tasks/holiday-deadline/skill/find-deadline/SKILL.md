---
name: find-deadline
description: Finds the date N business days after a start date, skipping weekends and public holidays for a given country/region. Use when asked for a deadline in business days.
---

# Find deadline

## Goal  
Compute the deadline: the date of the Nth business day after a provided start date, in a given country and optional region (e.g., "US", "DE", "US-CA", "DE-BY"). N is an integer between 1 and 30.

## Counting Rules  
- The start date itself never counts. Begin counting from the day immediately after the start date.  
- A business day is any day from Monday through Friday that is not an applying public holiday.  
- Weekend days (the two non‑working days at the end of each week) never count as business days, regardless of any holiday falling on them.  
- If a holiday falls on a weekend day, it is ignored and does not affect the count.

## Which Holidays Apply  
- A holiday applies only if its type includes "Public" (e.g., it is officially a public holiday). Types such as Bank, Optional, School, Authorities, or Observance do **not** apply.  
- The holiday must be either:  
  - Nationwide (applies to the entire country), or  
  - If a specific region is given (e.g., "US-CA", "DE-BY"), the holiday must be listed for that region.  
- If no region is provided, only nationwide public holidays apply; regional holidays are ignored.  
- The same calendar date may have multiple entries (e.g., a national bank holiday and a regional public holiday). The date is a holiday if **any** entry for it satisfies the type and applicability rules above.  
- A holiday that falls on a weekend day does not “count” – it does not shift the deadline and is not listed as skipped.

## How to Determine Holiday Dates  
You need to know which dates in the relevant period are public holidays according to the rules above. Use any reliable source – for example, a public holiday API, a well-known dataset, or manually computed rules – and you also need the day of the week for each date (standard Gregorian calendar). Ensure you have holiday data for at least the start year; if the counting could extend past New Year’s Day, also obtain data for the following year. The agent may use any tools (shell, Python, etc.) to fetch and process this information.

## Counting Procedure  
1. Set a counter to 0 (number of business days found).  
2. Set the current date to the day after the start date.  
3. While the counter is less than N:  
   - If the current date is a weekend day, skip it (do not count, do not record).  
   - Else check if it is an applying holiday (as defined above).  
     - If it is a holiday that falls on a weekday, skip it **and** record it as a skipped holiday.  
     - Otherwise, it is a business day – increment the counter by 1.  
   - Move to the next calendar date.  
4. When the counter reaches N, the current date is the deadline (the Nth business day).

## Output Requirements  
- **deadline**: The date of the Nth business day, formatted as YYYY-MM-DD.  
- **skipped_holidays**: A list of the dates (YYYY-MM-DD) of all applying holidays that were skipped during the counting process because they fell on a weekday (any day Monday through Friday). The list must be in chronological order (oldest first). If no holidays were skipped, provide an empty list.

## Edge Cases  
- If the start date itself is a weekend or a holiday, it is irrelevant – counting still starts the next day.  
- The deadline is always a business day (never a weekend or a holiday) because any such day would have been skipped.  
- The skipped holidays list includes only those holidays that were actually encountered and skipped while counting – i.e., they are strictly after the start date and strictly before the deadline.  
- Never decline a case; every case is answerable.

## Additional Notes  
- All date arithmetic follows standard Gregorian calendar rules.  
- Use the country and region codes exactly as provided; match holiday definitions accordingly.  
- Do not assume holidays beyond what the rules state – only public holidays with type “Public” and with the correct geographic scope are considered.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "deadline": "<the date of the Nth business day, YYYY-MM-DD>",
  "skipped_holidays": [
    "<string>"
  ]
}
```

Its fields:

- `deadline` (text): The date of the Nth business day, YYYY-MM-DD
- `skipped_holidays` (list): The dates of the applying holidays that fell on a weekday between the start and the deadline
