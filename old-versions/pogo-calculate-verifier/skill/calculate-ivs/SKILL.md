---
name: calculate-ivs
description: Finds every possible IV and level combo for a fresh, unchanged Pokémon from standard encounter types. Use when asked which spreads match a caught CP.
---

# Calculate ivs

## Job

Given a report of a fresh, unchanged Pokémon catch, find every IV spread (Attack, Defense and HP IV) and every level at which that exact catch could exist. A catch with no compatible spread is a valid result: the spread list is then empty.

## Inputs

The message gives the species, the encounter type, the caught CP, and possibly the max HP, the appraisal stars, the trainer level and some known IVs. Whatever is not given is unknown and puts no constraint on the search. The message also gives the species' base stats, the allowed levels and IV range for the encounter, and the CP multiplier of each allowed level.

## Calculation

You may use a shell or Python to enumerate the candidates. Try every allowed level and every IV triple in the allowed range. IVs are whole numbers.

- CP = floor(max(10, (base Attack + Attack IV) × sqrt(base Defense + Defense IV) × sqrt(base Stamina + HP IV) × (level multiplier)² / 10))
- Max HP = floor(max(10, (base Stamina + HP IV) × level multiplier))

Both are rounded down, never to the nearest integer.

A candidate is compatible when all of these hold:

- its computed CP equals the reported CP exactly;
- if a max HP is reported, its computed max HP equals it exactly;
- if appraisal stars are reported, the stars of its IV sum equal them: 0 stars for a sum below 23, 1 star for 23 to 29, 2 stars for 30 to 36, 3 stars for 37 to 44, and 4 stars for 45;
- if any IV is reported, it equals that IV.

Report each compatible IV triple once, with every allowed level at which it is compatible.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "pokemon": "<the species name>",
  "spreads": [
    {
      "attack": <a whole number: a whole number, not text>,
      "defense": <a whole number: a whole number, not text>,
      "hp": <a whole number: a whole number, not text>,
      "levels": [
        <a whole number: a whole number, not text>
      ]
    }
  ]
}
```

Its fields:

- `pokemon` (text): The species, as the message names it
- `spreads` (list): Every compatible IV spread and all its possible Pokémon levels; empty if none
  - `attack` (whole number): The Attack IV
  - `defense` (whole number): The Defense IV
  - `hp` (whole number): The HP IV
  - `levels` (list): Every level at which this spread is compatible, smallest first

List `spreads` sorted by `attack`, then `defense`, then `hp`, each smallest first.
