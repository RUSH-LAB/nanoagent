---
name: answer-question
description: Answer a question about a Houston freeway crash export (a CSV of crashes with date, hour, road, severity, vehicles, injuries, weather and lighting) by computing it from the rows.
---

# Answering questions about a crash export

The crash export is a CSV with one row per crash and these columns: `crash_id`, `date` (YYYY-MM-DD), `weekday` (Monday to Sunday), `hour` (0 to 23, the hour the crash happened), `road` (such as I-45, I-10, US-59, I-610, BW-8), `severity` (none, minor, serious or fatal), `vehicles` (how many were involved), `injuries` (how many people were hurt), `weather` (clear, rain or fog) and `lighting` (day or night). Load the whole file and compute the answer in code over every row it holds; never estimate from a sample.

## What the words mean

- A serious crash is one whose severity is serious or fatal.
- An injury crash, or a crash that injured or hurt someone, has at least one injury.
- Night and day are the `lighting` column's values.
- The weekend is Saturday and Sunday together.
- "Three or more vehicles" means `vehicles` is at least 3.
- How many people were injured or hurt is the sum of `injuries`, not a count of crashes.
- A question about how likely something is in each group, or about a group's rate, compares shares: the group's crashes that meet the condition divided by all of the group's crashes. A question about which group has the most compares counts.
- The median of an even number of values is the mean of the two middle ones.
- Filter only on what the question names: a question about one road counts only that road's crashes.

## Output format

End your reply with the answer alone inside `<answer>` and `</answer>`.

- A number: a count as a whole number, any other number rounded to 2 decimals (for example `14.5` or `12.88`), with no unit or percent sign.
- A value of a column (a road, a weather, an hour, a weekday): the value as the export spells it, an hour as its number (for example `16`). When several values tie for first, give every one of them, joined by `, `.

Nothing else goes inside the block.
