---
name: cache-trace
description: Trace a sequence of memory accesses through a set-associative cache with LRU or FIFO replacement - hits, misses, evictions and final contents.
---

# Trace a cache

Someone describes a cache (its number of sets, ways per set, block size in bytes and replacement policy, LRU or FIFO) and the byte addresses it is accessed with, in order, either in words or as a trace file with one hex address per line (`0x00001040`). A fully associative cache has one set; a direct-mapped one has one way per set. The cache starts empty unless they say otherwise. Trace every access.

## The rules

- **Block and set.** An address's block number is the address divided by the block size, rounded down; its set is the block number modulo the number of sets. Hits and evictions are about block numbers, never addresses.
- **Hit or miss.** An access hits when its block is already in its set; otherwise it misses.
- **Placing a block.** On a miss the block goes into the lowest-numbered empty way of its set. If the set is full, it replaces a block (which is evicted) as the policy says:
  - **LRU**: the block used least recently, where both bringing a block in and a hit on it count as using it.
  - **FIFO**: the block brought in earliest. A hit does not change anything under FIFO.
- The block that comes in takes the evicted block's way: the ways keep their places.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then:

1. one line per access, in order: `hit`, `miss`, or, when the miss evicts a block, `miss, evicts block ` and the evicted block's number (for example `miss, evicts block 3`);
2. `Hits: ` and the number of hits, then `Misses: ` and the number of misses, each on its own line;
3. one line per set, from set 0: `Set `, its number, `: ` and the block number in each way from way 0, `empty` for an empty way, separated by `, ` (for example `Set 1: 5, empty`);

then `</answer>` on a line of its own. Block numbers are decimal.
