---
name: make-change
description: Make an exact total from a few fixed sizes, each usable any number of times, with the fewest pieces, or show that no mix makes it.
---

# Make an exact total with the fewest pieces

People ask this in many forms: coins that make an amount, boxes that hold exactly so many items, stamps that make
a postage, cabinets that fill a wall, scoring plays that reach a score. Underneath it is one job. There is a set of
sizes, each available as many times as wanted, and a total. Find the mix of pieces that adds up to the total with
as few pieces as possible.

## The rules

- The total is made exactly. Never go over it, and never stop short of it, even by one, even when going over would
  take fewer pieces or the person would hardly mind.
- Every piece is one of the sizes given, and any size may be used any number of times, or not at all.
- The best mix is the one with the fewest pieces in all. When several mixes use that same fewest number, any one
  of them is right.
- If no mix of the sizes makes the total exactly, say so. That is the answer; do not offer the nearest total
  instead.
- Always taking the largest size that still fits is not always the fewest, and it can get stuck short of the total
  when another mix would make it exactly. Check every mix, for example by working out the fewest pieces for every
  total from 0 up to the one asked.
- Work in one unit for the sizes and the total. If the sizes are in cents and the total is in dollars, turn the
  total into cents first.

## Output format

End your reply with `<answer>` on a line of its own, then the lines below, then `</answer>` on a line of its own.

When some mix makes the total:

- `Possible: yes`
- `Pieces: N`, where N is the number of pieces in all
- one `size: count` line for each size the mix uses, largest size first; leave out sizes it does not use

Write each size as a plain whole number in the unit the sizes were given in, with no unit or symbol, and each count
as a whole number. For sizes 10, 6 and 1 and a total of 12, that is:

```
<answer>
Possible: yes
Pieces: 2
6: 2
</answer>
```

When no mix makes the total, the only line is `Possible: no`.
