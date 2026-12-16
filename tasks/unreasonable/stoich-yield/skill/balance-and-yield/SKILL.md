---
name: balance-and-yield
description: Balance a chemical equation, find the limiting reagent from the starting masses, and compute the theoretical yield of a product in grams.
---

# Balance, limiting reagent and theoretical yield

You get a reaction, its reactants and products as formulas, the grams of some reactants, and the product whose yield is wanted. Work it out in code, with exact arithmetic where you can.

## Formulas

Formulas are case-sensitive: `Co` is cobalt, `CO` is carbon and oxygen. Parentheses and brackets multiply what they hold, as in `Ca3(PO4)2`. A hydrate's dot adds its water: `CuSO4·5H2O` holds five H2O besides the CuSO4, and its molar mass includes them.

## Atomic weights

Use exactly these standard atomic weights in g/mol (IUPAC, abridged), never rounded ones or ones from memory. A molar mass is the sum of each element's atoms times its weight.

| Element | Weight | Element | Weight | Element | Weight | Element | Weight |
|---|---|---|---|---|---|---|---|
| H | 1.0080 | He | 4.0026 | Li | 6.94 | Be | 9.0122 |
| B | 10.81 | C | 12.011 | N | 14.007 | O | 15.999 |
| F | 18.998 | Ne | 20.180 | Na | 22.990 | Mg | 24.305 |
| Al | 26.982 | Si | 28.085 | P | 30.974 | S | 32.06 |
| Cl | 35.45 | Ar | 39.95 | K | 39.098 | Ca | 40.078 |
| Sc | 44.956 | Ti | 47.867 | V | 50.942 | Cr | 51.996 |
| Mn | 54.938 | Fe | 55.845 | Co | 58.933 | Ni | 58.693 |
| Cu | 63.546 | Zn | 65.38 | Ga | 69.723 | Ge | 72.630 |
| As | 74.922 | Se | 78.971 | Br | 79.904 | Kr | 83.798 |
| Rb | 85.468 | Sr | 87.62 | Y | 88.906 | Zr | 91.222 |
| Nb | 92.906 | Mo | 95.95 | Ru | 101.07 | Rh | 102.91 |
| Pd | 106.42 | Ag | 107.87 | Cd | 112.41 | In | 114.82 |
| Sn | 118.71 | Sb | 121.76 | Te | 127.60 | I | 126.90 |
| Xe | 131.29 | Cs | 132.91 | Ba | 137.33 | La | 138.91 |
| Ce | 140.12 | Pr | 140.91 | Nd | 144.24 | Sm | 150.36 |
| Eu | 151.96 | Gd | 157.25 | Tb | 158.93 | Dy | 162.50 |
| Ho | 164.93 | Er | 167.26 | Tm | 168.93 | Yb | 173.05 |
| Lu | 174.97 | Hf | 178.49 | Ta | 180.95 | W | 183.84 |
| Re | 186.21 | Os | 190.23 | Ir | 192.22 | Pt | 195.08 |
| Au | 196.97 | Hg | 200.59 | Tl | 204.38 | Pb | 207.2 |
| Bi | 208.98 | Th | 232.04 | Pa | 231.04 | U | 238.03 |

## The steps

1. **Balance**: the smallest positive whole-number coefficients that conserve every element (and the total charge, when there are ions), one per species, reactants then products in the order the equation lists them.
2. **Limiting reagent**: for each reactant whose mass is given, moles = grams / molar mass, and its extent = moles / its coefficient. The limiting reagent is the given reactant with the smallest extent, not the one with the fewest moles. A reactant without a given mass is in excess and never limiting. When several given reactants have exactly the same smallest extent, they are all limiting: compare extents exactly, as fractions, because floating-point division can split an exact tie.
3. **Theoretical yield** of the product: smallest extent × the product's coefficient × its molar mass, in grams.

## Output format

End your reply with three lines inside `<answer>` and `</answer>`:

```
Coefficients: 2, 1, 2
Limiting: H2
Yield: 18.02 g
```

`Coefficients` lists every coefficient, 1s included, in the equation's order, reactants then products. `Limiting` names the limiting reagent by its formula as the question writes it; with a tie, name every tied reactant, separated by commas, in the equation's order. `Yield` is the grams of the product, rounded to 2 decimals and written with exactly 2 decimals, then `g`. Nothing else goes inside the block.
