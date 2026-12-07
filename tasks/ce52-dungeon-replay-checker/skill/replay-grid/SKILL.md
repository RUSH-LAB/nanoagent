---
name: replay-grid
description: Replay a recorded run of our grid dungeon game by hand from its level file and replay log, giving the end state and every move the game must refuse.
---

# Replay a dungeon run

Our dungeon game is played on a rectangular map, one move at a time. It records every run as a replay log, and the
level is a plain text map. Replaying a log by hand against the map tells what the game should have done.

## The files

- **The level file** holds the map, one text row per line, top to bottom. Positions are `X Y`: X is the column,
  counted from 0 at the left; Y is the row, counted from 0 at the top. The tiles:
  - `#` wall; `.` floor;
  - `S` the start (floor once the player leaves it);
  - `K` a key, `C` a coin;
  - `D` a locked door;
  - `E` the exit.
- **The replay log** starts with lines beginning `#` (the game's header, not moves), then one move per line: the move
  number, counting from 1, and the move. `U` is up (Y minus 1), `D` down (Y plus 1), `L` left (X minus 1), `R`
  right (X plus 1), `W` waits in place. A `D` in the log is always the move down, never a door.

## The rules

The player starts on `S` with no keys and no coins, not escaped. Play every move in order.

1. Once the player has escaped, **every** later move is refused, waits included.
2. Otherwise a wait is always allowed and changes nothing.
3. A move onto a wall, or off the edge of the map, is refused.
4. A move onto a locked door needs a key: with at least one key, the player spends one, the door opens and the
   player steps onto it. Without a key the move is refused. An opened door stays open for good and is plain floor
   from then on; stepping on it again costs nothing.
5. Stepping onto a key or a coin picks it up (one more key or coin) and leaves floor behind. Each one is picked up
   once; coming back to that square gives nothing.
6. Stepping onto the exit escapes. It needs no key or coin.

A refused move changes nothing at all (position, keys, coins), and play goes on with the next move. Keep a list of
the numbers of the refused moves, as the log numbers them.

## Output format

End your reply with `<answer>` on a line of its own, then these five lines, then `</answer>` on a line of its own:

```
Position: X Y
Keys: N
Coins: N
Escaped: yes or no
Rejected: the refused move numbers in ascending order, separated by ", ", or none
```

`Keys` is the keys still held at the end (picked up minus spent). For example:

```
<answer>
Position: 3 4
Keys: 1
Coins: 2
Escaped: no
Rejected: 5, 9
</answer>
```
