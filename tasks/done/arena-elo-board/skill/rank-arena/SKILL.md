---
name: rank-arena
description: Turn an export of model arena votes into an Elo leaderboard, with each model's rating and its wins, losses and ties.
---

# Rank an arena

An arena shows a voter two models' answers side by side, as model A and model B, and the voter picks the better one. Its export is a CSV with one row per vote: `battle_id`, `timestamp`, `model_a`, `model_b`, `winner` and `voter`. `winner` is `model_a` or `model_b` (that side won), `tie`, or `tie (bothbad)` (both answers were bad); anything else, an empty cell included, is not a vote.

## Which rows count

Go through the rows in the order the votes happened, by `timestamp`, earliest first. Exports are usually in that order but not always (a file made by joining two servers' exports is not), so sort them yourself.

Skip a row when:

- its `battle_id` is the same as an earlier row's, whether that earlier row counted or was skipped: only the first vote of a battle counts;
- `model_a` and `model_b` are the same model;
- its `winner` is not exactly one of `model_a`, `model_b`, `tie` or `tie (bothbad)`.

Every other row is a battle.

## Ratings

A model gets the starting rating when it plays its first battle; a model that appears only in skipped rows is not on the leaderboard. The starting rating is 1000 and the K factor is 32, unless the person says their board uses other values.

Play the battles one at a time, in time order, each from the two models' ratings just before it. For a battle between A, rated `Ra`, and B, rated `Rb`:

- A's expected score is `Ea = 1 / (1 + 10 ** ((Rb - Ra) / 400))`, and B's is `1 - Ea`.
- A's score `Sa` is 1 if A won, 0 if B won and 0.5 for `tie` or `tie (bothbad)`; B's is `1 - Sa`.
- A's new rating is `Ra + K * (Sa - Ea)`, and B's is `Rb + K * ((1 - Sa) - (1 - Ea))`.

Keep the ratings unrounded throughout; round only when writing the leaderboard.

## Counts

For each model, over the battles it played: wins, losses and ties. A `tie (bothbad)` is a tie.

## The leaderboard

Sort the models by final rating, highest first; models whose ratings are the same to 2 decimals go in alphabetical order of their names. Number them 1, 2, 3, ... in that order, with no shared places, even for equal ratings.

## Output format

End your reply with `<answer>` on a line of its own, then one line per model in leaderboard order, `<place>. <model> <rating> <wins>-<losses>-<ties>`, the rating with exactly 2 decimals (for example `1. gemini-1.5-flash-002 1047.23 3-1-0`), then the line `Skipped: ` followed by the `battle_id` of every skipped row in time order, separated by `, ` (or `Skipped: none`), then `</answer>` on a line of its own.
