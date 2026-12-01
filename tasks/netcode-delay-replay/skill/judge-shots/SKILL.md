---
name: judge-shots
description: Determines which shots hit after lag compensation and which hit first in game time. Use it when given a shot log with latency and target history.
---

# Judge shots

## Task  
For every shot in the log, decide whether it hits a moving target after compensating for network latency and the server's fixed processing delay. Then identify which successful shot hit earliest in server-side game time.

## Input Data  
Each shot provides an identifier, the time the server received it, its network latency and its aim coordinates. The server gives its fixed processing delay, the maximum rewind time allowed and the hit radius.
- The target's history, with positions recorded at evenly spaced ticks from the first history tick through the last history tick. At each history tick, the target's x coordinate equals that tick's time, and the target's y coordinate is the same at every tick.

## Rewind Calculation  
For each shot, compute the rewind time as:

`rewind time = received time - latency - processing delay`

Then apply these rules:
- If the latency plus the processing delay is greater than the maximum rewind time, the shot is **too old** and can never hit.  
- Otherwise, if the rewind time is before the first history tick or after the last history tick, the shot has **no history** and can never hit.  
- A rewind time exactly equal to the last history tick is still valid.

## Target Position at the Rewind Time  
If the rewind time is valid:
- If it falls exactly on a recorded history tick, use that tick's target position directly.  
- If it falls between two recorded history ticks, linearly interpolate the target's x coordinate between the surrounding ticks. Round the interpolated x coordinate half up to the nearest whole unit. The y coordinate stays the same as in the history entries.

## Hit Test  
A shot hits exactly when the squared distance between its aim point and the interpolated target position is less than or equal to the square of its hit radius. Shots that do not satisfy this are misses and are not hits.

## Collecting Hits  
- Keep all shots that satisfy the hit test.  
- Keep them in the same order as they appear in the input, which is the order the server received them.  
- Ignore shots that are misses, too old, or have no history.

## First Hit  
Among the hits only:
- Find the one with the smallest rewind time.  
- If two or more hits have the same rewind time, choose the one that appears earlier in the input order.  
- If no shot hits, the first hit is `null`.

## Final Answer  
Report the list of identifiers for the shots that hit, in the input order. Also report the identifier of the first hit as defined above, or `null` if there are no hits.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "hits": [
    "<a shot's id, exactly as given>"
  ],
  "first_hit": <text or null: the hit with the earliest rewind_ms (the earlier in the shots' order on a tie), or null if none hit>
}
```

Its fields:

- `hits` (list): The shot_ids that hit after lag compensation, in the shots' order
- `first_hit` (text or null): The hit with the earliest rewind_ms (the earlier in the shots' order on a tie), or null if none hit
