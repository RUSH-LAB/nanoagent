---
name: decode-hamming
description: Decode received Hamming(7,4) words, correcting at most one flipped bit in each, and report the flipped position and the four data bits.
---

# Decode Hamming(7,4) words

Each received word is seven bits that carried four data bits through a noisy channel; at most one bit of each word
was flipped. The words come in the message or in a file the person gives (one per line, a column of a CSV, or after
a timestamp on each line); decode them in the order they appear.

## The layout

Number the bits 1 to 7 from the left. Positions 1, 2 and 4 are even-parity bits and positions 3, 5, 6 and 7 carry
the data:

- bit 1 makes bits 1, 3, 5, 7 even;
- bit 2 makes bits 2, 3, 6, 7 even;
- bit 4 makes bits 4, 5, 6, 7 even.

Use this layout even if another one is more familiar (such as data first, then parity).

## Decoding

1. Recompute the three checks. The syndrome is (check of bit 1) + 2 × (check of bit 2) + 4 × (check of bit 4),
   where each check is 1 if its bits have odd parity. It is the position of the flipped bit, or 0 if none flipped.
2. Flip that bit back. A flip in a parity bit (1, 2 or 4) leaves the data as received.
3. The data bits are bits 3, 5, 6 and 7 of the corrected word, in that order.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per received word in the
order given, then `</answer>` on a line of its own. Each line is the received word as given, a space, the flipped
position (1 to 7, or 0 if no bit flipped), a space, and the four data bits. For example:

```
<answer>
1010101 0 1101
1000101 3 1101
</answer>
```
