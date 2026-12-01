---
name: answer-question
description: Chooses which summary of a column answers a worded question and gives its numeric value. Use it when asked to select a statistic for a situation described in words.
---

# Answer question

## What the job is

You get a plain-English question about a column of numbers, followed by the numbers themselves. Decide which of eight summaries answers that question, compute that summary, and return the case, the chosen summary name, and its value.

## The eight summaries

- **mean**: the sum of all numbers divided by how many numbers there are.
- **median**: the middle number after sorting; with an even count, the average of the two middle numbers.
- **mode**: the number that appears most often.
- **range**: the largest number minus the smallest number.
- **spread**: the population standard deviation; for each number, take its difference from the mean, square it, average all those squares, then take the square root.
- **smallest**: the minimum number.
- **largest**: the maximum number.
- **total**: the sum of all numbers.

## How to choose

Match the situation described in the question to the summary that answers it:

- A typical value that should not be dragged around by extreme numbers → **median**.
- The value that occurs most often → **mode**.
- How far the numbers sit from their own average → **spread**.
- How much there was altogether → **total**.
- The largest or smallest number → **largest** or **smallest**.
- The span from smallest to largest → **range**.
- An ordinary average, with no special condition → **mean**.

The situation decides, not the presence of a single keyword.

## Computation rules

Use the numbers exactly as given. You may compute with any tools you have. Do not round intermediate steps. Round the final value (and only the final value) to 6 decimal places, half away from zero, and write it as a JSON number with trailing zeros dropped; a whole-number result is written as a whole number with no decimal point.

## Conventions and tie-breaks

- For the median, sort the numbers first. With an even count, take the average of the two middle numbers.
- For the mode, find the number with the greatest frequency.
- For spread, use the population standard deviation, not a sample version.
- The value you report is a plain number; do not attach units.

## Final answer

Give the case exactly as provided, the chosen summary using one of the eight names above, and the computed value. The choice and the value are judged separately, so both must be correct.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<the case name, exactly as given>",
  "statistic": "<one of mean, median, mode, range, spread, smallest, largest, total>",
  "value": <a number: what that summary comes to, rounded to 6 decimal places>
}
```

Its fields:

- `case` (text): The case answered, exactly as the task gave it
- `statistic` (one of `mean`, `median`, `mode`, `range`, `spread`, `smallest`, `largest`, `total`): The summary that answers the question
- `value` (number): What that summary comes to for that column, rounded to 6 decimal places
