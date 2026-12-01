---
name: evaluate-traffic-schedule
description: Evaluates repeating signal cycles for vehicle arrivals, returning signal color, crossing permission, and earliest legal crossing time. Use for traffic timing calculations.
---

# Evaluate traffic schedule

## Goal

You are given a set of vehicle arrivals and, for each intersection, a repeating signal cycle that always follows the order green, yellow, red. For each arrival, determine the signal color at that moment, whether the vehicle may cross immediately, the earliest time it can legally cross, and the wait in whole seconds.

## Input data

The message provides, for each intersection: the time (in whole seconds) when its green phase begins, and the durations of the green, yellow, and red phases (each a positive whole number of seconds). The cycle repeats indefinitely. For each vehicle arrival, you receive its identifier, the intersection it is approaching, and its arrival time (also a whole number of seconds). All times refer to the same scenario clock.

## Cycle position

For an intersection, the total cycle length is the sum of the three durations. For an arrival, compute its zero‑based position inside the cycle:

position = (arrival time - green phase start time) modulo cycle length

Use floor modulo so the result is always non‑negative. The phases cover positions as follows:

- **Green**: from position 0 up to (but not including) the green duration.
- **Yellow**: from the green duration up to (but not including) green duration + yellow duration.
- **Red**: all remaining positions in the cycle.

If an arrival time falls exactly on a phase boundary, it belongs to the phase that starts at that timestamp.

## Signal color and crossing rules

- If the position is inside the green interval, the signal is **green**. The vehicle may cross immediately: the earliest crossing time equals the arrival time and the wait is 0.
- If the position is inside the yellow interval, the signal is **yellow**. The vehicle cannot cross yet.
- If the position is inside the red interval, the signal is **red**. The vehicle cannot cross yet.

For any yellow or red arrival, the next green phase begins one full cycle from the current position. Compute the earliest crossing time as:

earliest crossing time = arrival time + cycle length - position

The wait is that difference (a positive whole number). A vehicle may cross immediately if and only if the signal is green.

## Output requirements

For every arrival, in the exact order supplied, report:

- The arrival’s identifier (copy exactly).
- The intersection’s identifier (copy exactly).
- The arrival time (copy exactly).
- The signal color: exactly “green”, “yellow”, or “red”.
- Whether the vehicle may cross immediately (true only when the signal is green).
- The earliest crossing time (a whole number).
- The wait in whole seconds (0 for green arrivals, otherwise a positive whole number).

All times and durations are whole numbers; no rounding is needed. Do not reorder the arrivals.

## Performing the calculations

Work through each arrival:

1. Identify the intersection’s cycle parameters.
2. Compute the cycle length and the arrival’s position.
3. Determine the phase from the position.
4. Set the signal color and the crossing‑permitted flag accordingly.
5. If not green, compute the earliest crossing time and the wait.
6. Record every value.

You may use any available tools (e.g., a shell, Python) to perform the arithmetic. Ensure the modulo operation returns a non‑negative remainder. Every case presented is solvable; do not decline any request.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "evaluations": [
    {
      "arrival_id": "<string>",
      "intersection_id": "<string>",
      "arrival_time": <a whole number: integer>,
      "signal_color": "<signal color at arrival>",
      "may_cross": <true or false: whether the vehicle may cross immediately>,
      "next_crossing_time": <a whole number: earliest scenario time at which the signal is green>,
      "wait_seconds": <a whole number: whole seconds from arrival until crossing is allowed>
    }
  ]
}
```

Its fields:

- `evaluations` (list): One evaluation per arrival, preserving the task's arrival order
  - `arrival_id` (text)
  - `intersection_id` (text)
  - `arrival_time` (whole number)
  - `signal_color` (text): Signal color at arrival
  - `may_cross` (true or false): Whether the vehicle may cross immediately
  - `next_crossing_time` (whole number): Earliest scenario time at which the signal is green
  - `wait_seconds` (whole number): Whole seconds from arrival until crossing is allowed
