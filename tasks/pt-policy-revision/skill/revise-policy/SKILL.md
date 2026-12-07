---
name: revise-policy
description: Pick a trading signal's confidence threshold from mature calibration feedback by scoring each candidate threshold with fixed error costs.
---

# Revise the confidence threshold

Each feedback row has an id, a signal strength (a whole number 0–100), whether the forecast was correct, when it was decided, when its outcome resolved, and its split (`calibration` or `holdout`). You are also given a cutoff time, the candidate thresholds (whole numbers; 101 means "never trade"), and the current threshold, which is one of the candidates.

## Steps

1. Keep only the mature calibration rows: split `calibration` and resolved at or before the cutoff (the cutoff itself counts). All times are UTC. Holdout rows and rows resolved after the cutoff are ignored entirely.
2. For every candidate threshold, add up the cost over the kept rows:
   - strength below the threshold (the signal abstains): 1;
   - strength at or above the threshold and the forecast was correct: 0;
   - strength at or above the threshold and the forecast was wrong: 3.
   Costs are whole numbers. With no kept rows, every candidate costs 0.
3. Choose the candidate with the lowest cost. On a tie, choose the one closest to the current threshold; if still tied, the smaller threshold.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: the chosen threshold, one `Cost at` line per candidate in ascending threshold order, and the ids of the kept rows sorted as plain text (character by character, so `t10` comes before `t2`), separated by `, `, or `none` if there are none.

```
<answer>
Chosen threshold: <threshold>
Cost at <threshold>: <cost>
Rows used: <id>, <id>, ...
</answer>
```
