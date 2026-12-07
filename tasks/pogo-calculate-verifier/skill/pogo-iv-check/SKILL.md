---
name: pogo-iv-check
description: Work out every Attack/Defense/HP IV spread and Pokémon level that fits a fresh Pokémon GO catch, from its CP, HP, encounter and appraisal.
---

# Checking a catch's IVs

A trainer tells you a Pokémon they just caught or hatched, unchanged since (no power-ups, evolution or trade): its species or regional form, CP, often its max HP, how they got it, sometimes their trainer level and the appraisal's stars. List every IV spread (Attack, Defense, HP, each 0 to 15) and Pokémon level that fits everything they said.

## Base stats and multipliers

Take them from the PokeMiners Game Master at the commit our group uses:

https://raw.githubusercontent.com/PokeMiners/game_masters/8e227be44f288d34463e23bf04e9b564d3c16f79/latest/latest.json

It is a JSON list of templates, each `{"templateId": ..., "data": {...}}`.

- A species' entry has `data.pokemonSettings` with `pokemonId` (e.g. `RAICHU`), `form` when it is a form (e.g. `RAICHU_ALOLA` for Alolan Raichu) and `stats`: `baseAttack`, `baseDefense`, `baseStamina`. A regional form has its own stats: use the form's entry, never the regular species'. For a species with no form named, use the entry with no `form`.
- The template `PLAYER_LEVEL_SETTINGS` has `data.playerLevel.cpMultiplier`, a list whose first entry is level 1's multiplier, the second level 2's, and so on. A fresh catch is always at a whole level.

## The formulas

With Attack = base Attack + Attack IV, Defense = base Defense + Defense IV, Stamina = base Stamina + HP IV and m the level's multiplier:

- CP = floor(Attack × √Defense × √Stamina × m² / 10), and at least 10.
- Max HP = floor(Stamina × m), and at least 10.

## What the encounter allows

| Encounter | Pokémon level | Each IV at least |
|---|---|---|
| Wild | 1 to the trainer level, at most 30 | 0 |
| Wild, weather-boosted | 6 to the trainer level + 5, at most 35 | 4 |
| Egg | the trainer level when the egg was **received** (not when it hatched), at most 20 | 10 |
| Field research | 15 | 10 |
| Raid | 20 | 10 |
| Raid, weather-boosted | 25 | 10 |

When the trainer level is not given, use the widest range the encounter allows (trainer level taken as 30 for wild catches; any level 1 to 20 for an egg).

## The appraisal

The stars depend only on the IV total (Attack + Defense + HP): 0 stars under 23, 1 star 23 to 29, 2 stars 30 to 36, 3 stars 37 to 44, and 4 stars (the pink stamp) for 45. Keep only spreads whose stars match.

## Finding the spreads

Try every spread allowed by the encounter's minimum, at every level it allows, and keep each spread and level whose CP is the caught CP, whose max HP is the stated HP (if given) and whose stars match (if given). If nothing fits, what they said cannot all be true; say so.

## Output format

Explain briefly, then end the reply with `<answer>`, one line per fitting spread and level as `<attack>/<defense>/<hp> at level <n>` (a spread that fits at two levels gets two lines), in any order, and `</answer>`, each on a line of its own. If nothing fits, the only line is `none`. For example:

```
<answer>
15/14/13 at level 20
14/15/13 at level 20
</answer>
```
