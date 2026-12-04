---
name: balance-and-yield
description: Balances a chemical reaction, finds the limiting reagent, and computes the theoretical yield of a target product. Use it when asked to solve a stoichiometry problem.
---

# Balance and yield

## Objective

Given a chemical reaction with some reactants and products, balance it, identify the limiting reagent(s) among the reactants that have a supplied mass, and compute the theoretical yield (in grams) of the target product.

## Input

The task is written in plain English. It will provide:
- The unbalanced or balanced chemical equation (reactants and products).
- The target product (the one whose yield is requested).
- The mass of each reactant that is supplied (in grams). Reactants without a mass are considered to be in excess.
- Optionally, atomic weights or molar masses. Use the given values if they are provided; otherwise use standard values (H=1.008, C=12.011, O=15.999, etc.).

## Procedure

1. **Identify the species**
   - Extract the reactants and products exactly as written in the equation, preserving their order.
   - Note the target product.

2. **Balance the equation**
   - Find the unique set of smallest positive integer coefficients, one per species, such that:
     - The number of atoms of each element is the same on both sides.
     - The total charge (if any charged species) is conserved.
     - The greatest common divisor (gcd) of all coefficients is 1.
   - These are the balanced coefficients.

3. **Compute molar masses**
   - For each species, calculate its molar mass using the atomic weights (given or standard). Keep at least 6 significant figures in intermediate values.

4. **Determine the limiting reagent**
   - For each reactant that has a given mass:
     - Moles = mass / molar_mass
     - Extent = moles / its coefficient
   - The limiting reagent(s) are the given reactant(s) with the smallest extent. If two extents differ by 1% or less, treat them as a tie. List all limiting reagents in the order of the reactants.
   - Reactants without a given mass are never limiting.

5. **Calculate theoretical yield**
   - Theoretical yield (grams of target) = smallest extent × target coefficient × target molar mass.
   - Report the value with at least 4 significant figures. It will be accepted within 0.1% of the exact value.

## Output Files

You must write two files: the answer file (as required by the platform) and a worksheet JSON file (whose structure is described below).

### Worksheet file

- **Path**: `worksheets/<slug>.json`
  - The slug is built as `<target>-from-<reactants>-<digest>.json`, where:
    - `<target>` and each `<reactant>` are the formulas as given, but any runs of non-alphanumeric characters (e.g., subscripts) are replaced with underscores (`_`).
    - The reactants are joined with `-` in the order they appear.
    - `<digest>` is a fixed-length string of hexadecimal characters. If the task provides a specific digest value, use that. Otherwise compute it as the first few hexadecimal characters of the SHA-256 hash of the task input (the exact text you received) after converting it to a compact JSON representation with keys sorted alphabetically.
  - The path must be relative to your working directory (i.e., start with `worksheets/`).
- **Content**: A JSON object with exactly these keys:
  - `reactants`: list of reactant formulas, as given.
  - `products`: list of product formulas, as given.
  - `reactant_coefficients`: list of integers, one per reactant, in the same order.
  - `product_coefficients`: list of integers, one per product, in the same order.
  - `limiting`: list of limiting reagent formulas (spelled as in the reactants), in order.
  - `theoretical_yield_g`: number, the calculated yield with at least 4 significant figures.
  - `path`: the full path string (same as the file location).

### Answer file

Write the answer file with the same contents as the worksheet, as required by the platform. Ensure all numbers are truthful and the path is identical to the one in the worksheet.

## Notes

- All masses are in grams, molar masses in g/mol.
- Do not round intermediate extents; apply the 1%‑tie rule only when comparing them.
- The balanced coefficients must be the smallest positive integers that work (gcd = 1).
- If the equation is already balanced with the smallest integer coefficients, use them.

## Reference data

The task's own data, the same for every case; use these values exactly:

`atomic_weights.json`:

```
{
  "source": "CIAAW (IUPAC Commission on Isotopic Abundances and Atomic Weights), Abridged Standard Atomic Weights, 2024 revision of the Atomic Weights 2021 report (Prohaska et al., Pure Appl. Chem. 94 (2022) 573-600; Zr, Gd and Lu revised in 2024): https://www.ciaaw.org/abridged-atomic-weights.htm",
  "retrieved": "2026-11-01",
  "units": "g/mol",
  "note": "Values transcribed exactly as printed, without their uncertainties. Elements 43 (Tc), 61 (Pm) and 84-89 (Po, At, Rn, Fr, Ra, Ac) have no standard atomic weight and are absent; the table stops at 92 (U).",
  "elements": [
    {
      "number": 1,
      "symbol": "H",
      "name": "hydrogen",
      "weight": "1.0080"
    },
    {
      "number": 2,
      "symbol": "He",
      "name": "helium",
      "weight": "4.0026"
    },
    {
      "number": 3,
      "symbol": "Li",
      "name": "lithium",
      "weight": "6.94"
    },
    {
      "number": 4,
      "symbol": "Be",
      "name": "beryllium",
      "weight": "9.0122"
    },
    {
      "number": 5,
      "symbol": "B",
      "name": "boron",
      "weight": "10.81"
    },
    {
      "number": 6,
      "symbol": "C",
      "name": "carbon",
      "weight": "12.011"
    },
    {
      "number": 7,
      "symbol": "N",
      "name": "nitrogen",
      "weight": "14.007"
    },
    {
      "number": 8,
      "symbol": "O",
      "name": "oxygen",
      "weight": "15.999"
    },
    {
      "number": 9,
      "symbol": "F",
      "name": "fluorine",
      "weight": "18.998"
    },
    {
      "number": 10,
      "symbol": "Ne",
      "name": "neon",
      "weight": "20.180"
    },
    {
      "number": 11,
      "symbol": "Na",
      "name": "sodium",
      "weight": "22.990"
    },
    {
      "number": 12,
      "symbol": "Mg",
      "name": "magnesium",
      "weight": "24.305"
    },
    {
      "number": 13,
      "symbol": "Al",
      "name": "aluminium",
      "weight": "26.982"
    },
    {
      "number": 14,
      "symbol": "Si",
      "name": "silicon",
      "weight": "28.085"
    },
    {
      "number": 15,
      "symbol": "P",
      "name": "phosphorus",
      "weight": "30.974"
    },
    {
      "number": 16,
      "symbol": "S",
      "name": "sulfur",
      "weight": "32.06"
    },
    {
      "number": 17,
      "symbol": "Cl",
      "name": "chlorine",
      "weight": "35.45"
    },
    {
      "number": 18,
      "symbol": "Ar",
      "name": "argon",
      "weight": "39.95"
    },
    {
      "number": 19,
      "symbol": "K",
      "name": "potassium",
      "weight": "39.098"
    },
    {
      "number": 20,
      "symbol": "Ca",
      "name": "calcium",
      "weight": "40.078"
    },
    {
      "number": 21,
      "symbol": "Sc",
      "name": "scandium",
      "weight": "44.956"
    },
    {
      "number": 22,
      "symbol": "Ti",
      "name": "titanium",
      "weight": "47.867"
    },
    {
      "number": 23,
      "symbol": "V",
      "name": "vanadium",
      "weight": "50.942"
    },
    {
      "number": 24,
      "symbol": "Cr",
      "name": "chromium",
      "weight": "51.996"
    },
    {
      "number": 25,
      "symbol": "Mn",
      "name": "manganese",
      "weight": "54.938"
    },
    {
      "number": 26,
      "symbol": "Fe",
      "name": "iron",
      "weight": "55.845"
    },
    {
      "number": 27,
      "symbol": "Co",
      "name": "cobalt",
      "weight": "58.933"
    },
    {
      "number": 28,
      "symbol": "Ni",
      "name": "nickel",
      "weight": "58.693"
    },
    {
      "number": 29,
      "symbol": "Cu",
      "name": "copper",
      "weight": "63.546"
    },
    {
      "number": 30,
      "symbol": "Zn",
      "name": "zinc",
      "weight": "65.38"
    },
    {
      "number": 31,
      "symbol": "Ga",
      "name": "gallium",
      "weight": "69.723"
    },
    {
      "number": 32,
      "symbol": "Ge",
      "name": "germanium",
      "weight": "72.630"
    },
    {
      "number": 33,
      "symbol": "As",
      "name": "arsenic",
      "weight": "74.922"
    },
    {
      "number": 34,
      "symbol": "Se",
      "name": "selenium",
      "weight": "78.971"
    },
    {
      "number": 35,
      "symbol": "Br",
      "name": "bromine",
      "weight": "79.904"
    },
    {
      "number": 36,
      "symbol": "Kr",
      "name": "krypton",
      "weight": "83.798"
    },
    {
      "number": 37,
      "symbol": "Rb",
      "name": "rubidium",
      "weight": "85.468"
    },
    {
      "number": 38,
      "symbol": "Sr",
      "name": "strontium",
      "weight": "87.62"
    },
    {
      "number": 39,
      "symbol": "Y",
      "name": "yttrium",
      "weight": "88.906"
    },
    {
      "number": 40,
      "symbol": "Zr",
      "name": "zirconium",
      "weight": "91.222"
    },
    {
      "number": 41,
      "symbol": "Nb",
      "name": "niobium",
      "weight": "92.906"
    },
    {
      "number": 42,
      "symbol": "Mo",
      "name": "molybdenum",
      "weight": "95.95"
    },
    {
      "number": 44,
      "symbol": "Ru",
      "name": "ruthenium",
      "weight": "101.07"
    },
    {
      "number": 45,
      "symbol": "Rh",
      "name": "rhodium",
      "weight": "102.91"
    },
    {
      "number": 46,
      "symbol": "Pd",
      "name": "palladium",
      "weight": "106.42"
    },
    {
      "number": 47,
      "symbol": "Ag",
      "name": "silver",
      "weight": "107.87"
    },
    {
      "number": 48,
      "symbol": "Cd",
      "name": "cadmium",
      "weight": "112.41"
    },
    {
      "number": 49,
      "symbol": "In",
      "name": "indium",
      "weight": "114.82"
    },
    {
      "number": 50,
      "symbol": "Sn",
      "name": "tin",
      "weight": "118.71"
    },
    {
      "number": 51,
      "symbol": "Sb",
      "name": "antimony",
      "weight": "121.76"
    },
    {
      "number": 52,
      "symbol": "Te",
      "name": "tellurium",
      "weight": "127.60"
    },
    {
      "number": 53,
      "symbol": "I",
      "name": "iodine",
      "weight": "126.90"
    },
    {
      "number": 54,
      "symbol": "Xe",
      "name": "xenon",
      "weight": "131.29"
    },
    {
      "number": 55,
      "symbol": "Cs",
      "name": "caesium",
      "weight": "132.91"
    },
    {
      "number": 56,
      "symbol": "Ba",
      "name": "barium",
      "weight": "137.33"
    },
    {
      "number": 57,
      "symbol": "La",
      "name": "lanthanum",
      "weight": "138.91"
    },
    {
      "number": 58,
      "symbol": "Ce",
      "name": "cerium",
      "weight": "140.12"
    },
    {
      "number": 59,
      "symbol": "Pr",
      "name": "praseodymium",
      "weight": "140.91"
    },
    {
      "number": 60,
      "symbol": "Nd",
      "name": "neodymium",
      "weight": "144.24"
    },
    {
      "number": 62,
      "symbol": "Sm",
      "name": "samarium",
      "weight": "150.36"
    },
    {
      "number": 63,
      "symbol": "Eu",
      "name": "europium",
      "weight": "151.96"
    },
    {
      "number": 64,
      "symbol": "Gd",
      "name": "gadolinium",
      "weight": "157.25"
    },
    {
      "number": 65,
      "symbol": "Tb",
      "name": "terbium",
      "weight": "158.93"
    },
    {
      "number": 66,
      "symbol": "Dy",
      "name": "dysprosium",
      "weight": "162.50"
    },
    {
      "number": 67,
      "symbol": "Ho",
      "name": "holmium",
      "weight": "164.93"
    },
    {
      "number": 68,
      "symbol": "Er",
      "name": "erbium",
      "weight": "167.26"
    },
    {
      "number": 69,
      "symbol": "Tm",
      "name": "thulium",
      "weight": "168.93"
    },
    {
      "number": 70,
      "symbol": "Yb",
      "name": "ytterbium",
      "weight": "173.05"
    },
    {
      "number": 71,
      "symbol": "Lu",
      "name": "lutetium",
      "weight": "174.97"
    },
    {
      "number": 72,
      "symbol": "Hf",
      "name": "hafnium",
      "weight": "178.49"
    },
    {
      "number": 73,
      "symbol": "Ta",
      "name": "tantalum",
      "weight": "180.95"
    },
    {
      "number": 74,
      "symbol": "W",
      "name": "tungsten",
      "weight": "183.84"
    },
    {
      "number": 75,
      "symbol": "Re",
      "name": "rhenium",
      "weight": "186.21"
    },
    {
      "number": 76,
      "symbol": "Os",
      "name": "osmium",
      "weight": "190.23"
    },
    {
      "number": 77,
      "symbol": "Ir",
      "name": "iridium",
      "weight": "192.22"
    },
    {
      "number": 78,
      "symbol": "Pt",
      "name": "platinum",
      "weight": "195.08"
    },
    {
      "number": 79,
      "symbol": "Au",
      "name": "gold",
      "weight": "196.97"
    },
    {
      "number": 80,
      "symbol": "Hg",
      "name": "mercury",
      "weight": "200.59"
    },
    {
      "number": 81,
      "symbol": "Tl",
      "name": "thallium",
      "weight": "204.38"
    },
    {
      "number": 82,
      "symbol": "Pb",
      "name": "lead",
      "weight": "207.2"
    },
    {
      "number": 83,
      "symbol": "Bi",
      "name": "bismuth",
      "weight": "208.98"
    },
    {
      "number": 90,
      "symbol": "Th",
      "name": "thorium",
      "weight": "232.04"
    },
    {
      "number": 91,
      "symbol": "Pa",
      "name": "protactinium",
      "weight": "231.04"
    },
    {
      "number": 92,
      "symbol": "U",
      "name": "uranium",
      "weight": "238.03"
    }
  ]
}
```

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "reactants": [
    "<string>"
  ],
  "products": [
    "<string>"
  ],
  "reactant_coefficients": [
    <a whole number: integer>
  ],
  "product_coefficients": [
    <a whole number: integer>
  ],
  "limiting": [
    "<string>"
  ],
  "theoretical_yield_g": <a number: the target's theoretical yield in grams, at least 4 significant figures>,
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `reactants` (list): The task's reactants, as given
- `products` (list): The task's products, as given
- `reactant_coefficients` (list): One positive integer per reactant, in the order of reactants
- `product_coefficients` (list): One positive integer per product, in the order of products
- `limiting` (list): The limiting reagent(s)
- `theoretical_yield_g` (number): The target's theoretical yield in grams, at least 4 significant figures
- `path` (text): The saved worksheet, worksheets/<slug>.json, relative to your working directory
