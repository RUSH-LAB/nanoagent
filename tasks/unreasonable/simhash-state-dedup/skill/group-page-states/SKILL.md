---
name: group-page-states
description: Group a crawler's page snapshots into page states with our SimHash rule, so captures that differ only by ads, clocks or session ids count as one state.
---

# Grouping page snapshots into page states

Each snapshot is a text file: one accessibility-tree node per line. Captures of the same screen differ only in noise lines (ad banners, clocks, session tokens, badges), so we compare them by SimHash rather than byte for byte. Compute this in code.

## SimHash of a snapshot

1. Split every line on whitespace. Each token counts once per occurrence, with weight 1.
2. A token's hash is the first 8 bytes of the SHA-256 of its UTF-8 text, read as a big-endian 64-bit integer.
3. For each bit 0 to 63, add 1 for every token whose hash has that bit set and subtract 1 for every token whose hash doesn't.
4. The fingerprint has a bit set exactly where that sum is positive (zero leaves it unset).

## Grouping

- The distance between two snapshots is the Hamming distance of their fingerprints (the number of differing bits).
- Two snapshots are linked when the distance is **at most 6**.
- A page state is a connected group of links: snapshots linked directly or through a chain of links belong together, even if the two ends of the chain are more than 6 apart.
- A snapshot linked to nothing is a page state on its own.
- Decide by the rule, not by how the pages look: two snapshots within 6 are one state even if a line differs.

A snapshot's id is its file name without `.txt`.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, one line per page state:

```
<answer>
cap-002, cap-007
cap-003
</answer>
```

Each line lists a state's snapshot ids A to Z, separated by `, `. Order the lines by their first id, A to Z. A to Z means plain character order, comparing the ids as text character by character, not by the numbers inside them.
