---
name: judge-shots
description: Decide which shots in a game server's log hit after lag compensation, and which hit came first in game time, from the shot log, the target's position history and the server's settings.
---

# Judge shots with lag compensation

Someone working on a multiplayer game gives you a server's shot log (`shots.csv`: `shot_id`, `received_ms`, `latency_ms`, `aim_x`, `aim_y`, in the order the server received them) and the target's position history (`target_history.csv`: `tick_ms`, `x`, `y`, in tick order), with the server's interpolation delay, its maximum rewind and the hit radius. Decide every shot as the server's lag compensation does.

## Each shot

1. **Rewind.** The shooter saw the world their latency plus the interpolation delay in the past: the rewound time is `received_ms - latency_ms - delay`.
2. **Too old.** If `latency_ms + delay` is more than the maximum rewind, the server does not rewind that far and the shot never hits. Exactly the maximum is still allowed.
3. **No history.** If the rewound time is before the first tick or after the last tick of the history, the shot never hits. A rewound time exactly on the last tick is fine.
4. **Where the target was.** On a tick, the target is at that tick's position. Between two ticks, interpolate `x` and `y` linearly between them, then round each to a whole unit, halves up (`17.5` is `18`, `-22.5` is `-22`).
5. **Hit.** The shot hits when `(aim_x - x)^2 + (aim_y - y)^2` is at most the radius squared: a shot exactly at the radius hits.

## The first hit

The first hit is the hit with the earliest rewound time, which need not be the first shot the server received. On a tie, take the one received earlier.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then two lines, then `</answer>` on a line of its own:

```
Hits: <the shot_ids that hit, in the log's order, joined by ", ">
First hit: <the first hit's shot_id>
```

If no shot hits, both lines say `none`: `Hits: none` and `First hit: none`.
