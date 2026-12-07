---
name: canonicalize-concepts
description: Clean the author keywords of an evidence gap map's studies into canonical concepts with the team's synonym list and plural rule, and save them as a CSV.
---

# Cleaning keywords into concepts for a gap map

An evidence gap map counts studies per concept, so spelling variants of one concept must become one. You get the studies' author keywords (usually the screening tool's CSV export, with columns `study_id`, `year` and `author_keywords`, the keywords joined by `; `; sometimes a few studies told in a message), the team's synonym list (a CSV with columns `term` and `canonical`), and whether plurals are merged for this map. Clean every keyword of every study by these steps, in order. Work them in code rather than by eye: small details decide the result.

## 1. Normalize

1. Lowercase the keyword.
2. Replace each `-`, `_` and `/` with a space.
3. Delete every character that is not a letter a–z, a digit or a space.
4. Collapse runs of spaces into one and trim both ends.
5. If nothing is left, drop the keyword.

## 2. Synonyms

The synonym list's terms are already normalized. If the normalized keyword is a `term`, replace it with its `canonical` form, and keep following: while the new form is itself a term that maps to something different, replace it again. A term that maps to itself is protected: it stays as it is. A keyword that was replaced, or that is a protected term, is final: skip step 3.

## 3. Plurals (only when the map merges plurals)

Only the keyword's last word changes; every other word stays as it is.

- If it ends in `ies`: a word longer than 4 letters ends in `y` instead (studies → study); a shorter one stays (ties).
- Otherwise a word ending in `ss`, `us` or `is` stays (class, corpus, analysis).
- Otherwise a word ending in `s` that is longer than 3 letters loses the `s` (models → model); a word of 3 letters or fewer stays (gas).

Then look the result up in the synonym list and follow it as in step 2. If it is not a term, it is final.

When the map keeps plurals, skip this step: the form after step 2 is final.

## 4. Each study

A study's concepts are its final forms, each once, sorted in plain character order. A study whose keywords all drop, or that has none, still has a row, with no concepts.

## Output format

Save a CSV file under the name you are asked for, with exactly two columns and this header: `study_id,concepts`. Write one row per study, every study included, sorted by `study_id` in plain character order (as text, so `S10` comes before `S2`). The `study_id` is the study's id as given. The `concepts` cell holds its concepts joined by `; ` (a semicolon and a space), sorted, and is empty when it has none. Leave the export and the synonym list as they are.
