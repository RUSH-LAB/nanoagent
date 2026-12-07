---
name: score-board
description: Score one board of a duplicate bridge pairs game under Law 77 and matchpoint it, from the club's results export or results told in words.
---

# Score and matchpoint a board

## The results

The club's results export is a CSV with one row per table per board: `Board`, `Table`, `NS Pair`, `EW Pair`, `Contract`, `By` (the declarer: N, E, S or W) and `Result`: `=` for exactly made, `+n` for n overtricks, `-n` for n down. A contract is a level (1 to 7) and a strain (C, D, H, S or NT), then `X` if doubled or `XX` if redoubled; `PASS` means the board was passed out (no declarer, no result). Results told in words give the same facts, often as tricks taken: the declarer needs the level plus 6 tricks.

Only the tables that played the board count. A missing table number is a table that did not play it.

## Vulnerability

The export does not say who is vulnerable: it is fixed by the board number, in the standard 16-board cycle, and repeats for boards 17 to 32 and beyond (board 17 is like board 1, board 21 like board 5):

| Board | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Vulnerable | None | N-S | E-W | Both | N-S | E-W | Both | None | E-W | Both | None | N-S | Both | None | N-S | E-W |

A declarer is vulnerable when their side is.

## Scoring (Law 77)

Declarer N or S plays for N-S, E or W for E-W.

Made: the declaring side scores the sum of

- the trick score, for the contract's tricks only: clubs and diamonds 20 a trick, hearts and spades 30, no-trump 40 for the first and 30 for each after; doubled times 2, redoubled times 4;
- each overtrick: undoubled 20 in clubs and diamonds, 30 in the others; doubled 100 (vulnerable 200); redoubled 200 (vulnerable 400);
- a game bonus of 300 (vulnerable 500) if the trick score is 100 or more, otherwise a part-score bonus of 50;
- a slam bonus: a small slam (level 6) 500 (vulnerable 750), a grand slam (level 7) 1000 (vulnerable 1500);
- 50 for making a doubled contract, 100 for a redoubled one.

Defeated: the defenders score, for the undertricks,

- undoubled: 50 each (vulnerable 100 each);
- doubled, not vulnerable: 100 for the first, 200 each for the second and third, 300 each from the fourth;
- doubled, vulnerable: 200 for the first, 300 each after;
- redoubled: twice the doubled amount.

A table's N-S score is the points when N-S score them, minus the points when E-W score them, and 0 when passed out.

## Matchpoints

With n tables on the board, the top is n - 1. A table's N-S matchpoints are 1 for each other table with a lower N-S score plus 1/2 for each other table with an equal one. Its E-W matchpoints are the top minus its N-S matchpoints.

## Output format

End your reply with `<answer>`, then one line per table that played the board, in increasing table number, then `</answer>`, each on a line of its own. A table's line is `Table <number>: <N-S score>, <N-S matchpoints>, <E-W matchpoints>`: the score a whole number, negative with a minus sign when E-W scored, and the matchpoints as numbers such as `3` or `2.5`. For example:

```
<answer>
Table 1: 420, 1.5, 1.5
Table 2: -50, 0, 3
Table 3: 420, 1.5, 1.5
Table 4: 450, 3, 0
</answer>
```
