---
name: score-game
description: Referees a five-letter word-guessing game, scoring each guess as hit, near, or miss and reporting whether it was solved and in how many attempts. Use it when asked to judge such a game.
---

# Score game

## Job

Referee one game of a five-letter word-guessing game. You are given the hidden word, which guesses are in the allowed-words list, the six-attempt limit, and every guess in order. Work out each guess's status and, for scored guesses, its five marks. Then report whether the game was solved and how many attempts were used.

## Data you are given

- The hidden word, which is five lowercase ASCII letters.
- Which guesses' lowercase forms are in the allowed-words list: that list is the authority for whether a five-letter guess is a valid word.
- The guesses, in the order they were made, with their original spelling preserved.
- The maximum number of scored attempts, which is six.

## Deciding each guess

Process the guesses in the order given.

1. If the game is already over, the guess is **unplayed**.
2. Otherwise, if the guess is invalid, it is **invalid**.
3. Otherwise, the guess is **scored**.

A guess is invalid when:

- the exact written guess is not exactly five ASCII letters, or
- its lowercase form is not in the allowed-words list.

Lowercase each guess before comparing it with the hidden word or checking the allowed-words list.

- An invalid guess has no pattern and does not use an attempt.
- A scored guess uses one attempt.
- The game ends as soon as a scored guess equals the hidden word, or as soon as six guesses have been scored.
- Every guess after the game has ended is unplayed, even if it would otherwise be invalid. An unplayed guess has no pattern and does not use an attempt.

## Computing the pattern

For each scored guess, produce five marks left to right.

First pass, HITs:

- Compare each position of the lowercased guess with the same position of the hidden word.
- If they are equal, mark **HIT** and consume that copy of the letter in the hidden word.

Second pass, NEAR and MISS:

- For each position not already marked HIT, go left to right.
- If the lowercased guess letter has an unused copy in the hidden word outside the positions that were marked HIT, mark **NEAR** and consume that copy.
- Otherwise mark **MISS**.

This means HIT copies are counted first, and no letter is marked HIT or NEAR more times than the hidden word contains it.

## Result

- Solved is true when a scored guess equals the hidden word.
- Attempts is the number of scored guesses, not counting invalid or unplayed guesses.
- Report each guess in the original order with its original spelling, its status, and its pattern if scored. Invalid and unplayed guesses have no pattern.

You may use a shell or Python to compute the marks; the rules above are authoritative. All needed data is in the message.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "feedback": [
    {
      "guess": "<the guess, exactly as written>",
      "status": "<one of scored, invalid, unplayed>",
      "pattern": [
        "<one of HIT, NEAR, MISS: five marks in all, or the whole list is null for an invalid or unplayed guess>"
      ]
    }
  ],
  "solved": <true or false: whether a scored guess equals the hidden word>,
  "attempts": <a whole number: how many guesses are scored>
}
```

Its fields:

- `feedback` (list): One entry per guess, in the order the guesses were made
  - `guess` (text): The guess, exactly as written
  - `status` (one of `scored`, `invalid`, `unplayed`): The guess's status
  - `pattern` (list or null): The 5 marks of a scored guess, left to right, each `HIT`, `NEAR` or `MISS`; null for an invalid or unplayed guess
- `solved` (true or false): Whether a scored guess equals the hidden word
- `attempts` (whole number): How many guesses are scored
