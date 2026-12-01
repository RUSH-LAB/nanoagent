---
name: week-plan
description: Plans a week of free-time watching from a watchlist, assigning each episode to the day it finishes and recording each show's final state. Use it when asked to schedule viewing.
---

# Week plan

## Job

Plan a week of watching from a watchlist and the week's free-time blocks. Work out which episodes end on each day, and each show's final state. You may use a shell or Python to compute it.

## Order

- Watch the shows in the order they appear in the watchlist, and each show's episodes in their numbered order.
- A show is finished, or has left, before the next show starts. Never skip ahead to a shorter episode or a later show.

## Fitting episodes into blocks

- An episode must fit whole inside one block: it may start no earlier than the block's start and must end at or before its end.
- If the next episode does not fit in the time left, the rest of that block is wasted and you move on to the next block.
- Blocks never merge, even when one ends exactly when another begins. An episode cannot span two blocks.
- Do not assume the watchlist gets finished just because the total free time is at least the total runtime; simulate block by block.

## Leaving times

- Before starting an episode, check whether it would end after its show's leaving time. If so, the show is done: its remaining episodes stay unwatched and watching moves to the next show at once, in the same block if time remains.
- Ending exactly at the leaving time is allowed.
- If an episode would end in time but does not fit in the block, the block rule applies instead.

## Days and midnight

- An episode counts for the day it ends on.
- Midnight opens a new day: an episode ending at 00:00 or later counts for the new day, not the one before.

## Final state

Each show ends the week in one of three states:

- `finished`: every episode was watched; `finished_at` is when the last one ended.
- `left`: episodes are unwatched, and either the leaving check stopped the show during the week, or its leaving time is at or before the end of the last block.
- `out-of-time`: episodes are unwatched and neither of those holds. A week with no blocks at all leaves every show `out-of-time`, whatever its leaving time.

A show that is not `finished` has `finished_at` null and lists its unwatched episode numbers in watchlist order; a `finished` show has `unwatched` `[]`.

Every time is written `YYYY-MM-DD HH:MM` (24-hour, no time zone) and every day `YYYY-MM-DD`. Titles are written exactly as the watchlist gives them.

## Files to write

Pick a run token: 16 lowercase hex digits of your choice (such as one from `secrets.token_hex(8)`). Use the same token as `run` in `answer.json` and in every file below.

Besides `answer.json`, write these four files under `reports/<run>/`, relative to your working directory, each a JSON object with exactly the keys listed:

- `reports/<run>/run.json`: `run` (the token).
- `reports/<run>/watchlist.json`: `run` (the token) and `watchlist` (the watchlist file's name, exactly as the user gives it).
- `reports/<run>/free_time.json`: `run` (the token) and `free_time` (the free-time file's name, exactly as the user gives it).
- `reports/<run>/plan.json`: `task`, `days` and `shows`:
  - `task`: an object with `watchlist` and `free_time`, the two file names exactly as given.
  - `days`: an object with one key per calendar day from the week's first day through its last, each mapping to the list of episodes ending that day in the order watched, each episode an object with `show`, `episode` (its number) and `end`; `[]` for a day with nothing watched.
  - `shows`: an object with one key per show title, each mapping to an object with `outcome` (`finished`, `left` or `out-of-time`), `finished_at` and `unwatched`.

`answer.json` holds the same plan: `task` as in `plan.json`, `run`, `days` as a list with one entry per day of the week in date order (including days with nothing watched), and `shows` as a list with one entry per show.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "task": {
    "watchlist": "<string>",
    "free_time": "<string>"
  },
  "run": "<your run token: 16 lowercase hex digits>",
  "days": [
    {
      "date": "<a local calendar day \"YYYY-MM-DD\">",
      "episodes": [
        {
          "show": "<the show's title, exactly as the watchlist writes it>",
          "episode": <a whole number: the episode's number, as the watchlist gives it>,
          "end": "<when the episode ends, a local date and time; the day it falls on is the day it counts for>"
        }
      ]
    }
  ],
  "shows": [
    {
      "show": "<the show's title, exactly as the watchlist writes it>",
      "outcome": "<one of finished, left, out-of-time>",
      "finished_at": <text or null: when its last episode ended, or null when it was never finished>,
      "unwatched": [
        <a whole number: an unwatched episode's number>
      ]
    }
  ]
}
```

Its fields:

- `task` (object): The task input, exactly as given
  - `watchlist` (text)
  - `free_time` (text)
- `run` (text): Your run token, the same one the files under `reports/<run>/` use
- `days` (list): Every day of the week, in order, including the days nothing was watched
  - `date` (text): A local calendar day "YYYY-MM-DD"
  - `episodes` (list): The episodes ending that day, in the order they were watched; [] for none
    - `show` (text): The show's title, exactly as the watchlist writes it
    - `episode` (whole number): The episode's number, as the watchlist gives it
    - `end` (text): When the episode ends, a local date and time; the day it falls on is the day it counts for
- `shows` (list): Every show in the watchlist, in its order
  - `show` (text): The show's title, exactly as the watchlist writes it
  - `outcome` (one of `finished`, `left`, `out-of-time`)
  - `finished_at` (text or null): When its last episode ended, or null when it was never finished
  - `unwatched` (list): The episode numbers never watched, in order; [] when the show was finished

List `shows` sorted by `show`, A to Z (plain character order, as Python's sorted() gives).
