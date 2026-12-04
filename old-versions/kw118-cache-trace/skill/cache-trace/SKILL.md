---
name: cache-trace
description: Simulates a set-associative cache with LRU from a memory trace, returning hits, evictions, line contents, and counts, and writes result.json. Use when asked to compute cache outcomes.
---

# Cache trace

## Purpose

Compute and save a verified cache-trace result per the task's specifications.

## Input

You are given, in plain language:
- A list of memory addresses (nonnegative integers) in the order they are accessed.
- The block size (a positive integer).
- The number of sets (a positive integer).
- The number of ways per set (a positive integer).
- The replacement policy (always LRU; use LRU exactly as defined here).

## Simulation

- For each address, compute block = address divided by block size, using integer division (floor).
- Compute set = block modulo the number of sets.
- The cache has the given number of sets, each with the given number of ways. All ways start empty, and an empty way holds the value -1.
- Process addresses in order, using the 0‑based access index as the current time.

### On each access

- If the block already appears in that set:
  - This access is a hit: record `true` for hit status, and record -1 for evicted.
  - Update that line’s last‑use time to the current access index.
- If the block does not appear in that set (a miss):
  - Record `false` for hit status.
  - If there is an empty way in that set, place the block in the lowest‑numbered empty way and record -1 for evicted.
  - If the set is full, evict the line in that set with the smallest last‑use time. Record the old block number for evicted, and put the new block in that way. If ties (should not occur), evict the one in the lowest‑numbered way.

### End of simulation

- Count the number of `true` entries as hit count.
- Count the number of `false` entries as miss count.
- For each set, list the block numbers currently in its ways in ascending way order, using -1 for empty ways. Collect these lists into a single list of lists.

## Output file

Write a file named `result.json` in the current working directory. The file must be a valid JSON object containing exactly the following keys and nothing else:
- `hits`: a list of booleans, one per access, `true` for hit, `false` for miss.
- `evicted`: a list of integers, one per access; each is the evicted block number if something was evicted, otherwise -1.
- `lines`: a list of lists; each inner list is the way contents for one set, in way order, with -1 for empty ways.
- `hit_count`: the total number of hits.
- `miss_count`: the total number of misses.

Do not include any other keys. Ensure the JSON is syntactically valid.

## Verification

- The lengths of `hits` and `evicted` must equal the number of addresses.
- Each inner list in `lines` must have length equal to the number of ways.
- Re‑compute the hit and miss counts from `hits` to confirm they match.

## Failure handling

Compute the result directly from the given information. If any necessary value is missing or unclear, do not write or submit the output file. Stop without creating anything.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "result": {
    "hits": [
      <true or false: boolean>
    ],
    "evicted": [
      <a whole number: integer>
    ],
    "lines": [
      [
        <a whole number: integer>
      ]
    ],
    "hit_count": <a whole number: hit count>,
    "miss_count": <a whole number: miss count>
  }
}
```

Its fields:

- `path` (text): path
- `result` (object): result
  - `hits` (list): hits
  - `evicted` (list): evicted
  - `lines` (list): lines
  - `hit_count` (whole number): hit count
  - `miss_count` (whole number): miss count
