---
name: rank-arena
description: Builds an Elo leaderboard from a battle log, applying supplied update results and skipping invalid records. Use it when given a battle log and asked for standings.
---

# Rank arena

## Overview

Process the battle log in the order it is given. For each record, decide whether it is a valid battle. For every valid battle, update the ratings of the two models using the provided Elo update result that matches their current ratings and the outcome. Count wins, losses, and ties. Then rank all models that played at least one valid battle.

## Reading the log

The log is a list of records, each containing two model names, an outcome (winner), a battle identifier, and possibly other fields. Process records one by one, preserving the given order.

## Skipping invalid records

Skip a record (do not count it as a valid battle) if any of these is true:

- The battle identifier is the same as any earlier record's identifier, whether that earlier record was skipped or not.
- The two model names are the same (i.e., a model plays against itself).
- The outcome (winner) is not exactly one of: the first model, the second model, “tie”, or “tie (bothbad)”.
- Any other value for the outcome also causes the record to be skipped.

Every other record is a valid battle.

## Initial ratings

Each model starts with the case's initial rating when it first appears in a valid battle.

- A model that appears only in skipped records does not appear on the leaderboard at all.
- If a model appears in multiple valid battles, it keeps its rating from previous battles; it does not reset.

## Applying the Elo update

For each valid battle, in log order:

1. Look at the current ratings of the two models (their ratings immediately before this battle).
2. Look at the outcome (whether the first model wins, the second model wins, or it is a tie).
3. Find the case's provided Elo update result that corresponds to that exact pair of current ratings and that outcome. The case gives a set of update results; each result tells you the two new ratings for the next battle.
4. Set both models' ratings to those new values before moving to the next battle.

Do **not** compute the ratings yourself, and do **not** round them. Use the exact numbers provided. If a battle's situation (current ratings and outcome) does not have a matching result, that would be an inconsistency in the case data; but every case is constructed so that a result exists.

## Counting statistics

For each model, count over the valid battles:

- **Wins**: number of battles where the outcome is that model (i.e., that model is the winner).
- **Losses**: number of battles where the other model wins.
- **Ties**: number of battles where the outcome is “tie” or “tie (bothbad)”. Both count as a tie.
- **Battles**: wins + losses + ties.

## Sorting and ranking

Take all models that have at least one valid battle. Sort them:

1. By rating, highest first.
2. If two or more models have exactly the same rating, sort them alphabetically by model name.

Assign ranks starting at 1 for the first entry, then 2, 3, and so on.

## Output

Produce the leaderboard with one row per model, containing its rank, model name, final rating (exactly as it was after the last valid battle, or the initial rating if the model played only one battle), and the counts of wins, losses, ties, and total battles.

Also produce a list of the battle identifiers of every skipped record, in the order they appear in the log. If no records are skipped, this list is empty.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "leaderboard": [
    {
      "rank": <a whole number: the row's place, 1 for the highest rating>,
      "model": "<the model>",
      "rating": <a number: number>,
      "wins": <a whole number: valid battles the model won>,
      "losses": <a whole number: valid battles the model lost>,
      "ties": <a whole number: valid battles that were a tie or a tie (bothbad)>,
      "battles": <a whole number: valid battles the model played>
    }
  ],
  "skipped": [
    "<string>"
  ]
}
```

Its fields:

- `leaderboard` (list): Every model that played a valid battle, highest rating first
  - `rank` (whole number): The row's place, 1 for the highest rating
  - `model` (text): The model
  - `rating` (number)
  - `wins` (whole number): Valid battles the model won
  - `losses` (whole number): Valid battles the model lost
  - `ties` (whole number): Valid battles that were a tie or a tie (bothbad)
  - `battles` (whole number): Valid battles the model played
- `skipped` (list): The battle_id of every skipped record, in log order
