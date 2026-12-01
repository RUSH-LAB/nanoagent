---
name: rank-arena
description: Replays a battle log to compute Elo ratings and produce a ranked leaderboard. Use it when asked for the Elo leaderboard from an arena log.
---

# Rank arena

## Job

You are given an arena battle log. Process every record in the order it appears. Build an Elo leaderboard from the valid battles. You may use a shell or Python for arithmetic.

## Valid battles

Go through the records in log order. Skip a record if any of these is true:

- its battle identifier is the same as a battle identifier in any earlier record, whether that earlier record was skipped or not;
- the two models named in the record are the same model;
- the winner is not exactly one of: the first model's name, the second model's name, `tie`, or `tie (bothbad)`.

Every other record is a valid battle. Skipped records do not affect ratings or counts.

## Ratings

A model's rating starts at the given initial rating when it first appears in a valid battle. A model that appears only in skipped records is not on the leaderboard.

For each valid battle, in log order, update the two models' ratings with the given K factor. Let `rating_a` be the current rating of the first model and `rating_b` the current rating of the second model. Compute:

```text
expected_a = 1 / (1 + 10 ** ((rating_b - rating_a) / 400))

new_rating_a = rating_a + K * (score_a - expected_a)

new_rating_b = rating_b + K * ((1 - score_a) - (1 - expected_a))
```

Use `score_a = 1` when the winner is the first model, `score_a = 0` when the winner is the second model, and `score_a = 0.5` when the winner is `tie` or `tie (bothbad)`.

Use the ratings before the battle, then replace both ratings with the new ratings before the next battle. Do not round any rating or intermediate value.

## Counts

For each model that appears in a valid battle, count over valid battles only:

- wins: times the model was the winner;
- losses: times the model was the loser;
- ties: times the battle was `tie` or `tie (bothbad)`;
- battles: wins + losses + ties.

## Ordering

Sort models by rating, highest first. Models with exactly the same rating are sorted alphabetically by model name. Ranks are 1, 2, 3, ... in that sorted order.

## Skipped records

Report the battle identifier of every skipped record, in the order the records appear in the log. Include every skipped record, including records skipped because the identifier had already appeared, because the two models were the same, or because the winner was not one of the accepted values.

## Your answer

Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "leaderboard": [
    {
      "rank": "<a whole number, not text: the row's place, 1 for the highest rating>",
      "model": "<the model>",
      "rating": "<a number, not text: number>",
      "wins": "<a whole number, not text: valid battles the model won>",
      "losses": "<a whole number, not text: valid battles the model lost>",
      "ties": "<a whole number, not text: valid battles that were a tie or a tie (bothbad)>",
      "battles": "<a whole number, not text: valid battles the model played>"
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
