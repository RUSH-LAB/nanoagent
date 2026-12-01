---
name: judge-pairs
description: Judges sentence pairs for equivalent meaning, checking people, places, numbers and roles. Use for paraphrase-equivalence tasks in batches of four.
---

# Judge pairs

## Overview

You are given a batch number and 4 sentence pairs. For each pair, decide whether the two sentences mean the same thing: the same people, places, things, numbers, and dates, each in the same role. Moving a phrase or rewording it keeps meaning; swapping who did what to whom, or changing which name goes with which title or place, or which word a modifier belongs to, changes meaning.

## Input

For each pair you see sentence A, sentence B, a note whether the two sentences use exactly the same words (this is only a hint), and a list of the stretches where they differ (also only hints). Use these only to see what moved; they are not verdicts.

## Rules

- Every batch contains between 1 and 3 pairs that mean the same; the rest are different. Use this as a sanity check but do not force a count.
- Judge each pair independently in order p1 to p4. Do not let earlier decisions influence later ones.
- An awkward or ungrammatical sentence B can still mean the same as A.

## Method

For each pair, do three short steps:

1. For every difference listed, write one line describing what that difference binds in sentence A and what it binds in sentence B. "Binds" means which person, place, thing, number, date, or role is attached to the changed words. If a phrase moves, note where it was and where it is now, and what it refers to.
2. Say whether any binding differs between A and B. That is, does any changed element now refer to a different entity, or fill a different grammatical role (like subject vs object, doer vs receiver)?
3. Answer `different` if any binding differs; otherwise answer `same`.

Do not go back over a pair you have already judged. If you are unsure after the three steps, choose the verdict you judge more likely.

## Constraints

Your entire response, including any reasoning, must fit within 2,048 tokens. A cut‑off answer scores 0 for the whole batch, so if you cannot tell, make your best guess.

## Output

Output a JSON object containing the batch number and one verdict (`same` or `different`) for each pair, in the order p1, p2, p3, p4. Follow the exact JSON structure given in the request.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "batch": <a whole number: the batch number, as given>,
  "first": {
    "p1": "<one of same, different>"
  },
  "second": {
    "p2": "<one of same, different>"
  },
  "third": {
    "p3": "<one of same, different>"
  },
  "fourth": {
    "p4": "<one of same, different>"
  }
}
```

Its fields:

- `batch` (whole number): The batch number, as given
- `first` (object): The verdict for pair p1
  - `p1` (one of `same`, `different`): same when sentences A and B mean the same thing, different when they do not
- `second` (object): The verdict for pair p2
  - `p2` (one of `same`, `different`): same when sentences A and B mean the same thing, different when they do not
- `third` (object): The verdict for pair p3
  - `p3` (one of `same`, `different`): same when sentences A and B mean the same thing, different when they do not
- `fourth` (object): The verdict for pair p4
  - `p4` (one of `same`, `different`): same when sentences A and B mean the same thing, different when they do not
