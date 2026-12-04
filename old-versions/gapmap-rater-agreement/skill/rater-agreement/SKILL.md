---
name: rater-agreement
description: Computes Fleiss' kappa among selected raters for GapMap research-gap labels as an exact fraction. Use it when asked to measure inter-rater agreement on proposed gaps.
---

# Rater agreement

## Goal

Given a ratings table for research gaps and a specified subset of raters, calculate Fleiss' kappa over the complete gaps, plus each gap's majority label and unanimity.

## Input

- A table lists gaps, each with a gap ID.
- Each gap may have ratings from some raters. A missing rater means that rater did not rate that gap.
- The task specifies which raters are selected; only those raters count.
- The table's labels come in a fixed order, given with the table.

## Selected raters

Use only ratings from the selected raters. Ignore all other raters for every calculation.

## Complete gaps

A gap is complete if every selected rater has rated it.

Let:

- N = number of complete gaps
- n = number of selected raters
- M = N × n

## Vote totals over complete gaps

For each complete gap, count the number of selected raters who gave each label.

Then, over all complete gaps:

- S = sum, over every complete gap and every label, of (that label's count in that gap)²
- For each label, total its votes across all complete gaps. If a label received no votes, its total is 0. Keep these totals in the table's label order.
- T = sum of the squares of those label totals

## Fleiss' kappa

Compute:

kappa = ( M × (S − M) − (n − 1) × T ) / ( (n − 1) × ( M × M − T ) )

Reduce to lowest terms.

- The denominator must be positive.
- The numerator carries the sign.
- If M × M equals T, kappa is null. This occurs when there are no complete gaps or when every vote on the complete gaps is for the same label.
- Otherwise kappa may be negative.

## Majority and unanimity

For every gap, using only selected raters:

- Majority is the label with strictly more selected votes than any other label.
- Majority is null if there is a tie for the most votes or if no selected rater rated the gap.
- Unanimous is true only if the gap is complete and every selected rater gave the same label; otherwise it is false.

Every gap of the table gets an entry, including gaps that are not complete, sorted by gap ID in plain string order.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "dataset": "<one of small, standard, edge-cases>",
  "raters": [
    "<string>"
  ],
  "complete_gaps": <a whole number: N, the number of complete gaps>,
  "label_totals": [
    {
      "label": "<a label of the table>",
      "votes": <a whole number: the selected raters' votes for the label over the complete gaps only, possibly 0>
    }
  ],
  "kappa": {
    "numerator": <a whole number: the numerator, carrying the sign>,
    "denominator": <a whole number: the denominator, positive; the fraction is in lowest terms>
  },
  "gaps": [
    {
      "gap_id": "<a gap of the table>",
      "majority": <text or null: the label with strictly more selected votes than any other, or null on a tie or with no selected vote>,
      "unanimous": <true or false: true only if every selected rater rated the gap and all gave the same label>
    }
  ]
}
```

Its fields:

- `dataset` (one of `small`, `standard`, `edge-cases`): The task's dataset, copied unchanged
- `raters` (list): The task's raters, copied unchanged
- `complete_gaps` (whole number): N, the number of complete gaps
- `label_totals` (list): One entry per table label, in the table's labels order
  - `label` (text): A label of the table
  - `votes` (whole number): The selected raters' votes for the label over the complete gaps only, possibly 0
- `kappa` (object or null): Fleiss' kappa over the complete gaps as an exact reduced fraction, or null when M squared equals T
  - `numerator` (whole number): The numerator, carrying the sign
  - `denominator` (whole number): The denominator, positive; the fraction is in lowest terms
- `gaps` (list): Every gap of the table, sorted by gap_id
  - `gap_id` (text): A gap of the table
  - `majority` (text or null): The label with strictly more selected votes than any other, or null on a tie or with no selected vote
  - `unanimous` (true or false): True only if every selected rater rated the gap and all gave the same label
