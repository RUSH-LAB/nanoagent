---
name: evaluate-traffic-schedule
description: Work out the signal color each arriving vehicle sees at a fixed-cycle traffic light, whether it may cross, and when it can next cross.
---

# Evaluate a traffic-light schedule

Each intersection runs a fixed cycle that repeats forever in the order green, yellow, red. It is described by the time green starts (whole seconds on a shared clock) and the green, yellow and red durations (positive whole seconds). Each vehicle arrival has an id, the intersection it comes to, and an arrival time in whole seconds.

## Steps

For every arrival:

1. Cycle length = green + yellow + red.
2. Position in the cycle = (arrival time − green start) modulo cycle length, using floor modulo so the position is never negative. An arrival before the stated green start still has a position: count backwards through earlier cycles.
3. The phase:
   - green for positions 0 up to but not including the green duration;
   - yellow from the green duration up to but not including green + yellow;
   - red for the rest of the cycle.
   A time exactly on a boundary belongs to the phase that starts there (position equal to the green duration is yellow; position equal to green + yellow is red; position 0 is green).
4. A vehicle may cross only on green.
   - Green: it may cross now; next crossing time = arrival time, wait = 0.
   - Yellow or red: it may not cross; next crossing time = arrival time + cycle length − position (the start of the next green), wait = next crossing time − arrival time.

All values are whole numbers; nothing is rounded.

## Result

Write `crossings.csv` with exactly this header and one row per arrival, in the order the arrivals were given:

```
arrival_id,signal,may_cross,next_crossing_time,wait_seconds
```

- `arrival_id`: copied exactly.
- `signal`: `green`, `yellow` or `red`.
- `may_cross`: `yes` or `no`.
- `next_crossing_time` and `wait_seconds`: whole numbers, no units.
