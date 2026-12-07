---
name: audit-bloom-memory
description: Audit a Bloom filter used as an exploration bot's already-tried memory against the bot's exact action log, finding false positives, false negatives and corruption.
---

# Auditing a Bloom-filter already-tried memory

An exploration bot keeps two records of the actions it has tried (keys such as `p07:a3`): an exact action log, and a Bloom filter it checks before each action so it never repeats one. You are given the filter (a saved snapshot and the code that reads and writes it), the log, and the actions to check, and you find where the filter disagrees with the log.

## The filter

Load the snapshot with the filter code you are given, or reproduce that code exactly: the same hash functions, bit positions and byte order. A key is in the filter (the filter answers "tried") only when **every one** of its bit positions is set; one clear bit means "not tried". Never guess the hashing or the byte order; read them from the code.

## The log

The log is the truth about what was tried. A key was tried when the log holds an entry recording an actual attempt at it (a `TRY` line), whatever that attempt's outcome: an action that failed or timed out was still tried. An entry recording that the bot **skipped** an action because the filter answered "tried" (a `SKIP` line) is the filter's answer, not an attempt: on its own it never makes a key tried.

## The audit

Check each action you are asked about (every key in the list given, each once):

- a **false positive** is in the filter but was not tried;
- a **false negative** is not in the filter but was tried;
- any other key is right.

A sound Bloom filter can give false positives but never a false negative, so the filter is **corrupted** exactly when at least one checked key is a false negative. False positives alone never mean corruption.

## Output format

Explain briefly what you found, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly these three lines and nothing else:

```
<answer>
False positives: <the false-positive keys>
False negatives: <the false-negative keys>
Corrupted: <yes or no>
</answer>
```

Write the keys exactly as given, separated by a comma and a space, sorted in plain character order (`p03:a1` before `p12:a0`), or `none` when there are none. For example:

```
<answer>
False positives: p04:a2, p11:a5
False negatives: none
Corrupted: no
</answer>
```
