---
name: find-spiking-error
description: Finds the error-log template whose count rises most between the first and second halves of a generated log. Use it when asked to identify a spiking ERROR template.
---

# Find spiking error

## Goal

You are looking for the ERROR template whose count increased most from the first half of a log to the second half. The log is a file already in your workspace, at the path the message gives; read it there, and use that path exactly as supplied.

## Split the log

Count the log's lines. Divide the total by 2 and discard any remainder; call this the midpoint.

- The first half is lines 1 through the midpoint.
- The second half is lines midpoint + 1 through the last line.

## Build a template from each line

Each log line has a timestamp, a severity level, a service name, and a message. Ignore the timestamp.

Mask the message in this order:

1. Every double-quoted string becomes `"<STR>"`: the quotation marks stay and everything between them is replaced.
2. UUIDs become `<UUID>`.
3. IPv4 addresses, with or without a port, become `<IP>`.
4. `0x`-prefixed hexadecimal numbers become `<HEX>`.
5. Standalone runs of 8 or more hexadecimal characters that contain at least one decimal digit become `<HEX>`.
6. Split the message on whitespace; every token that still contains a digit becomes `<NUM>`.

Join the tokens with single spaces. The full template is the severity level, the service name, and the masked message, joined by single spaces. Preserve the severity and service exactly as they appear in the line.

## Count candidates in each half

For each half separately, count how many times each full template appears. Keep the 200 most frequent templates from each half as the candidate set. A template qualifies if it is in at least one of those two sets. If a half has fewer than 200 distinct templates, keep all of them.

Only consider templates whose full text starts with `ERROR `. For each such template, use 0 as its count in any half where it does not appear.

## Choose the spiking template

For each eligible ERROR template, compute:

increase = count in the second half - count in the first half

Select the template with the largest increase. If two or more templates tie, select the one whose full template text is smallest in lexicographic order. Use the exact template string and exact whole-number counts.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "file": "<the log generated for the seed and line count, logs/app-<seed>-<lines>.log>",
  "template": "<the ERROR template whose count grew the most from the first half to the second half>",
  "first_half_count": <a whole number: that template's count in lines 1 to lines // 2>,
  "second_half_count": <a whole number: that template's count in lines lines // 2 + 1 to lines>
}
```

Its fields:

- `file` (text): The log generated for the seed and line count, logs/app-<seed>-<lines>.log
- `template` (text): The ERROR template whose count grew the most from the first half to the second half
- `first_half_count` (whole number): That template's count in lines 1 to lines // 2
- `second_half_count` (whole number): That template's count in lines lines // 2 + 1 to lines
