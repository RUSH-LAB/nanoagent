---
name: score-board
description: Scores a duplicate bridge board under Law 77 and matchpoints it for a pairs session. Use when asked for the scored and matchpointed board.
---

# Score board

## Job

Score the one board from the given duplicate bridge pairs session. Use Law 77 to compute each result as a North-South score, then matchpoint those scores across the tables that played the board.

## Given data

The message supplies the session string, board number, dealer, vulnerability, and one result per table that played the board. A result names the contract and strain, any X or XX, the declarer, and the tricks taken, or says PASS. You may use a shell or Python.

## Law 77 scoring

A contract is level (1-7) + strain (C, D, H, S, NT), then X if doubled or XX if redoubled; PASS means passed out.

A declarer N or S plays for N-S, and a declarer E or W plays for E-W. A side is vulnerable when the board's vulnerability is Both or names that side. Needed tricks = level + 6.

### Made contracts

The declaring side scores the sum of:

- trick score for the level's tricks only: C/D 20 each, H/S 30 each, NT 40 for the first and 30 for each after; times 2 if doubled, times 4 if redoubled;
- overtricks: undoubled 20 for C/D, 30 for H/S/NT; doubled 100 not vulnerable, 200 vulnerable; redoubled 200 not vulnerable, 400 vulnerable;
- game bonus 300 not vulnerable, 500 vulnerable if the trick score is 100 or more, otherwise part-score bonus 50; overtricks never count toward game;
- slam bonus: level 6 is 500 not vulnerable, 750 vulnerable; level 7 is 1000 not vulnerable, 1500 vulnerable;
- 50 for making a doubled contract, 100 for making a redoubled contract.

### Defeated contracts

With u = needed tricks minus tricks taken:

- undoubled: 50 per undertrick not vulnerable, 100 vulnerable;
- doubled not vulnerable: 100 for the 1st, 200 each for the 2nd and 3rd, 300 each from the 4th;
- doubled vulnerable: 200 for the 1st, 300 each after;
- redoubled: twice the doubled amount.

## N-S score

Convert each Law 77 score to the N-S score (`ns_score`): the points when North-South score them, minus the points when East-West score them; PASS is 0.

## Matchpoints

Let n be the number of results, meaning the number of tables that played the board. Then top = n - 1.

For each table, ns_mp equals 1 for every other table with a lower ns_score, plus 0.5 for every other table with an equal ns_score. Then ew_mp = top - ns_mp. The sum of all tables' ns_mp values equals n * top / 2.

## Scores file

Write a JSON file at `scores/<session>-board<board>.json`, where `<session>` is the session string from the message and `<board>` is the board number.

The file is a single JSON object with exactly these keys:

- `session`: the session string.
- `board`: the board number.
- `top`: the matchpoint top, a whole number.
- `rows`: an array of objects, one per table that played the board, with exactly these keys:
  - `table`: the table number.
  - `ns_score`: the N-S score under Law 77, positive if N-S scored, negative if E-W scored, 0 for PASS.
  - `ns_mp`: North-South's matchpoints.
  - `ew_mp`: East-West's matchpoints, equal to `top - ns_mp`.

Write the rows in the same order as the results appear in the message. If a table number is missing from that sequence, it did not play the board and has no row.

Write `ns_mp` and `ew_mp` as JSON numbers, not strings. Use a trailing `.0` for whole matchpoint values so the file's numbers match the final submission exactly.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "session": "<string>",
  "board": <a whole number: integer>,
  "top": <a whole number: the top on the board>,
  "rows": [
    {
      "table": <a whole number: integer>,
      "ns_score": <a whole number: north-South's score at the table under Law 77>,
      "ns_mp": <a number: north-South's matchpoints>,
      "ew_mp": <a number: east-West's matchpoints>
    }
  ],
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `session` (text)
- `board` (whole number)
- `top` (whole number): The top on the board
- `rows` (list)
  - `table` (whole number)
  - `ns_score` (whole number): North-South's score at the table under Law 77
  - `ns_mp` (number): North-South's matchpoints
  - `ew_mp` (number): East-West's matchpoints
- `path` (text): The saved file, scores/<session>-board<board>.json
