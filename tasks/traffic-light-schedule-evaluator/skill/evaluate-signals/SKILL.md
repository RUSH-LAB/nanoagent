---
name: evaluate-signals
description: For vehicles or pedestrians reaching fixed-time traffic signals, work out the light each one met, the earliest time it could cross and how long it waited.
---

# What light each arrival met, and when it could cross

You get fixed-time signal plans and arrivals. Each signal repeats green, then yellow, then red, with the same lengths in whole seconds, all day; a plan gives the clock time one green begins and the three lengths. Arrivals give who arrived, at which signal and at what clock time (H:MM:SS on the same day). Plans and arrivals come in the message or as files, such as a signal timing export (`Intersection`, `Green start`, `Green (s)`, `Yellow (s)`, `Red (s)`) and an arrival log (`Vehicle`, `Intersection`, `Arrived`). Work it out in code.

## The light at an arrival

The cycle is green + yellow + red seconds long and runs both ways from the green start: an arrival before the green start falls in an earlier cycle. The arrival's position in its cycle is (arrival − green start) modulo the cycle length, taken as a number from 0 up to one less than the cycle (a floored modulo, as Python's `%` gives, even for arrivals before the green start).

- **Green** from position 0 up to, not including, the green length.
- **Yellow** from the green length up to, not including, green + yellow.
- **Red** for the rest of the cycle.

A changeover second belongs to the phase that starts then: arriving exactly when yellow comes on is yellow.

## Crossing and waiting

Only green lets an arrival through. In this study an arrival that meets yellow stops, the same as on red. So:

- On green, it crosses at its arrival time and waits 0 s.
- On yellow or red, it crosses when the next green begins: arrival time + cycle length − position. The wait is that time minus the arrival time.

## Output format

End your reply with one line per arrival inside `<answer>` and `</answer>`, in the order the arrivals are given:

```
bus 7: red, cross at 7:42:30, wait 12 s
bus 8: green, cross at 7:42:41, wait 0 s
```

Each line is the arrival's name as given, then the light it met (`green`, `yellow` or `red`), the crossing time as H:MM:SS and the wait in whole seconds. Nothing else goes inside the block.
