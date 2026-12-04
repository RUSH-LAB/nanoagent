---
name: answer-question
description: Answers questions about Houston crashes by counting and comparing values in the supplied crash data. Use it when asked to compute crash statistics.
---

# Answer question

## Task
Your job is to answer the question about the Houston crashes using only the crash data supplied in your message. You may use a shell, Python, or other available tools for calculations.

## Data values
First read the supplied data and note how each attribute is written. Use the dataset's exact spelling for categorical values. Write a number as plain digits, with no thousands separators; write an hour as its number.

## Conditions
Apply every stated condition in the question at the same time (AND).
If the question says "or", handle each alternative separately and combine the counts, making sure not to count the same crash twice if it satisfies both alternatives.

## Calculations
For a share or percentage, divide the count matching the question's condition by the appropriate total count.
For a percentage, multiply by 100 and report the result on the 0 to 100 scale, not as a decimal proportion.
For an average, use the arithmetic mean.
For a median, sort the values and take the middle value; with an even number of values, take the average of the two middle values.

## Units, rounding, and ties
- How-many questions: report an integer count.
- Average, median, and percentage questions: round the value to two decimal places, halves up, then drop any trailing zeros and a trailing decimal point (12.50 becomes 12.5, 40.00 becomes 40, 7.125 becomes 7.13).
- "Which" questions: return the exact value as the dataset spells it. If several values are equally valid, include all of them in the answer.

## Final answer
Return only the answer value. Do not add explanations, labels, units, or a percent sign.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "answer": "<the answer alone>"
}
```

Its fields:

- `answer` (text): The answer alone
