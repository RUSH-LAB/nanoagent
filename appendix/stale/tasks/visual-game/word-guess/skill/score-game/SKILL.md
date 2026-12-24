---
name: score-game
description: Referee one game of a five-letter word-guessing game against the allowed-word list, giving each guess's marks, whether it was solved and the attempts used.
---

# Referee a word-guessing game

The request gives the hidden word (five lowercase letters), the guesses in the order they were typed, exactly as typed, and the game's allowed-word list (one word per line). A game allows six scored attempts.

## Each guess, in order

1. If the game is already over, the guess is **unplayed**.
2. Otherwise, if it is invalid, it is **invalid**: it does not use an attempt.
3. Otherwise it is **scored** and uses one attempt.

A guess is invalid when it is not exactly five ASCII letters, or when its lowercase form is not in the allowed-word list. Letter case does not matter otherwise: lowercase every guess before checking the list or comparing it with the hidden word.

The game is over as soon as a scored guess equals the hidden word, or once six guesses have been scored. Every later guess is unplayed, even one that would be invalid.

## Marks of a scored guess

Five marks, left to right, in two passes:

1. **HIT** wherever the guess's letter equals the hidden word's letter at that position. Each HIT uses up that letter of the hidden word.
2. Then, left to right over the other positions: **NEAR** if the hidden word still has an unused copy of that letter (outside the HIT positions), using it up; otherwise **MISS**.

So no letter is marked HIT or NEAR more times than the hidden word holds it, and HITs claim their copies first: `error` against `rover` is NEAR NEAR MISS NEAR HIT.

## Output format

End your reply with `<answer>` on a line of its own, then one line per guess in the order typed, `Guess `, its number (1, 2, ...), `: ` and either its five marks separated by spaces or the word `invalid` or `unplayed`; then `Solved: yes` or `Solved: no`; then `Attempts: ` and the number of scored guesses; then `</answer>` on a line of its own:

```
<answer>
Guess 1: NEAR NEAR MISS NEAR HIT
Guess 2: invalid
Guess 3: HIT HIT HIT HIT HIT
Guess 4: unplayed
Solved: yes
Attempts: 2
</answer>
```
