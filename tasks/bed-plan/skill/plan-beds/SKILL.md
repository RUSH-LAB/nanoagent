---
name: plan-beds
description: Work out which vegetable beds can take each crop this spring from the garden diary, the seed list and the rotation rules.
---

# Which bed can take what

A gardener wants to plant some crops this spring, in 2027, and needs to know which beds each one may go in. Work it
out from the whole diary, every year of it: what a bed grew years ago can still rule a crop out.

## Reading the diary

- `Bed N: planted X` and `Bed N: sowed X` mean X grew in bed N that year. Anything started in the greenhouse, in pots
  or on the windowsill has not been in a bed.
- `Bed N: cleared the X` means X is gone from the bed. A crop planted or sown in a bed and not cleared since is still
  in the ground.
- `Bed N: found clubroot` records the disease in that bed.
- Other remarks, plans and wishes change nothing.

The seed list gives each crop's family. Varieties are listed there under their crop, so a variety is its crop.

## The rules

A crop may go in a bed only if all of these hold. Each crop asked about is judged on its own, as if it were the only
new one.

1. Nothing is still in the ground in that bed.
2. No crop of the same family has grown there in the last three growing years, which are 2024, 2025 and 2026. The
   daisy family (lettuce and its relatives) is the exception: it only needs one year's break, 2026.
3. Cabbage family crops may not go in a bed where clubroot has been found in the last seven years, 2020 to 2026.
4. Onion family and pea and bean family crops may not be neighbours: a bed is ruled out for one of these families if
   a bed next to it has a crop of the other family still in the ground. Beds are in one row, so bed 3 is next to beds
   2 and 4.

## Output format

End your reply with `<answer>`, then one line per crop asked about, in alphabetical order, then `</answer>`, each tag
on a line of its own. Each line is `crop | beds`, with the crop named as the seed list names it and the bed numbers
in increasing order separated by commas, or `none`.

For example:

<answer>
carrot | 1, 4
leek | none
</answer>
