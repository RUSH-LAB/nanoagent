---
name: purged-walk-forward
description: Lay out purged walk-forward train, validation and test folds over the trading sessions in a daily price file, with gaps for the label horizon and an embargo.
---

# Purged walk-forward folds

## The sessions

The sessions are the dates of the daily price file's rows, in order: the trading days the data holds, not calendar days. Count in rows; never add a weekend or holiday that is not in the file.

## The gap

A label looking `h` sessions ahead is still maturing for `h` sessions after the period it describes, and the embargo `e` drops a further `e` sessions. So between training and validation, and again between validation and test, `gap = h + e` sessions are left out of every set. Both gaps are the same.

## The folds

The first fold starts at the first session:

- train: the next `train` sessions;
- skip `gap` sessions;
- validation: the next `validation` sessions;
- skip `gap` sessions;
- test: the next `test` sessions.

Each next fold starts `test` sessions later than the one before (the windows roll forward by the test length). A fold is kept only when its whole test window is in the file; the test window may end on the file's last session. Stop at the first fold that does not fit: an incomplete fold is never shown.

## Output format

End your reply with `<answer>`, then one line per fold, first fold first, then `</answer>`, each on a line of its own. Each line gives each set's first and last session:

```
<answer>
Fold 1: train 2024-01-02 to 2024-06-24; validation 2024-07-05 to 2024-08-29; test 2024-09-11 to 2024-10-08
</answer>
```

When not even one fold fits, the only line is `Folds: none`.
