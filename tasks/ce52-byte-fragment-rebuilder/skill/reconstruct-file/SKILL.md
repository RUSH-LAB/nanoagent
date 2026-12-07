---
name: reconstruct-file
description: Rebuild a file from the parts an interrupted ranged download left behind, and report which bytes are missing or conflict.
---

# Rebuild a file from download parts

A download that fetches a file in byte ranges, over several connections, leaves a state file `<name>.download.json` and a folder `<name>.parts/`. The state file's `content_length` is the size of the whole file in bytes. Each part is named `<start>-<end>.part`, or `<start>-<end>.retry<N>.part` for a range fetched again: `<start>` and `<end>` are the first and last byte of the range it asked for, counted from 0.

## What a part covers

A part holds the bytes it received, in order, starting at byte `<start>`. A part that was cut short holds fewer bytes than its range asked for, and an empty part holds none: a part covers exactly the bytes it holds, never the rest of its range. Parts may overlap.

## Each byte of the file

For every byte position from 0 to `content_length - 1`, look at every part that covers it:

- no part covers it: the byte is **missing**;
- every part covering it holds the same value: the byte is that value, however many parts agree;
- the parts covering it hold two or more different values: the byte is a **conflict**. There is no first-wins, last-wins or majority rule: one disagreeing part makes a conflict, however many others agree.

## Status

- `conflict` if any byte is a conflict, even if some bytes are also missing;
- otherwise `incomplete` if any byte is missing;
- otherwise `complete`.

## The rebuilt file

Only when the status is `complete`, write the rebuilt file, every byte in order, to `<name>` in the working folder. Otherwise do not create it. Leave the state file and the parts as they are.

## The answer

End your reply with these lines:

```
<answer>
Status: <complete, incomplete or conflict>
Missing: <ranges>
Conflicts: <ranges>
</answer>
```

`<ranges>` lists every maximal run of consecutive missing (or conflicting) bytes as `<first>-<last>`, both byte positions included and counted from 0, in ascending order and separated by `, `; a single byte is written `<n>-<n>`. Write `none` when there are none. For example `Missing: 100-199, 4096-4096`.
