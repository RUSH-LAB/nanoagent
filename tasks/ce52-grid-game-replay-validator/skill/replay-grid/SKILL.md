---
name: replay-grid
description: Replay a recorded run of the dungeon grid game on its level file and report the final state, the rejected inputs and the final map.
---

# Replaying a dungeon run

The dungeon game is played on a grid level, one input at a time. A run's recording lists the player's inputs; replaying it on the level gives the state the game should end with. Use this to check what the game did with a run, for example when a tester reports a bug.

## The files

A **level file** is the map, one text line per row, top row first. Positions are (x, y), counted from 0: x is the column from the left, y the row from the top. The tiles:

- `S` the start, where the player begins;
- `.` floor;
- `#` wall;
- `K` a key;
- `C` a coin;
- `D` a locked door;
- `E` the exit.

A **recording** has one input per line: the frame number, then `UP`, `DOWN`, `LEFT`, `RIGHT` or `WAIT`. Lines starting with `#` are comments. Replay the inputs in the order listed.

## The rules

The player starts on `S` with 0 keys, 0 coins and not escaped. For each input in turn:

- `UP`, `DOWN`, `LEFT`, `RIGHT` try to move one tile (y - 1, y + 1, x - 1, x + 1). `WAIT` stays in place.
- A move off the edge of the map or into `#` is **rejected**.
- Moving into a locked door `D` needs a key: it uses up one key, the door opens for good (it becomes floor), and the player moves onto it. With no key, the move is rejected. An opened door is plain floor from then on and never costs another key.
- Moving onto `K` picks up a key and onto `C` picks up a coin; the tile becomes floor, so each is picked up once.
- Moving onto `E` escapes; the exit stays `E`, and no key or coin is needed.
- Once the player has escaped, **every** later input is rejected, `WAIT` included.
- A rejected input changes nothing; carry on with the next one.

## The final map

The level as it is at the end: `S` becomes `.` (never draw the player), picked-up keys and coins and opened doors are `.`, and everything else (walls, the exit, untouched keys, coins and doors) is as in the level file.

## Output format

Explain briefly what happens in the run, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly these lines in this order:

```
<answer>
Position: 8 4
Keys: 0
Coins: 1
Escaped: yes
Rejected: 1890, 2213
Map:
##########
#...#....#
#..##.#..#
##########
</answer>
```

- `Position:` the final x and y, separated by a space.
- `Keys:` the keys still held (picked up minus used on doors).
- `Coins:` the coins picked up.
- `Escaped:` `yes` or `no`.
- `Rejected:` the frame numbers of the rejected inputs, in recording order, as written in the recording (without leading zeros), separated by `, `; `none` when no input is rejected.
- `Map:` alone on its line, then every row of the final map, top first.
