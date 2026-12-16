---
name: rater-agreement
description: Compute Fleiss' kappa as an exact fraction, with each gap's majority label and unanimity, for chosen raters of GapMap research-gap ratings.
---

# Rater agreement

The ratings sheet has one row per proposed research gap (`gap_id`, the two concepts) and one column per rater (`R1`, `R2`, ...), holding that rater's label, or blank when the rater did not rate the gap. The person says which raters count and which labels the study used, in codebook order (`novel`, `partly_novel`, `not_novel`, or a subset).

## Rules

- **Selected raters only.** Count only the raters the person names; every other column is ignored everywhere.
- **Complete gaps.** A gap is complete when every selected rater rated it. Kappa and the vote totals use complete gaps only. Let N be the number of complete gaps, n the number of selected raters, and M = N × n.
- **Votes.** For each complete gap, count the selected raters' votes for each label. S is the sum, over every complete gap and every label, of that count squared. Each label's total is its votes over all complete gaps (possibly 0), and T is the sum of the squared totals.
- **Kappa.** kappa = (M × (S − M) − (n − 1) × T) / ((n − 1) × (M × M − T)), as a fraction in lowest terms with a positive denominator; the numerator carries the sign and may be negative. When M × M equals T (no complete gaps, or every vote on them for one label), there is no kappa.
- **Majority**, for every gap (complete or not), from the selected raters' votes: the label with strictly more votes than any other. A tie for the most votes, or no selected vote at all, means no majority.
- **Unanimous** only when the gap is complete and every selected rater gave the same label.

## Output format

Explain briefly what the numbers say, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
Complete gaps: 8
Votes: novel 11, partly_novel 6, not_novel 7
Kappa: 17/60
G01: novel, unanimous
G02: novel
G03: none
</answer>
```

- `Complete gaps:` N.
- `Votes:` each label the study used, in codebook order, with its total over the complete gaps.
- `Kappa:` the reduced fraction `numerator/denominator` (such as `-2/9`), or `none` when there is no kappa.
- Then one line per gap of the sheet, sorted by gap id: the gap id, then its majority label or `none`, followed by `, unanimous` when it is unanimous.
