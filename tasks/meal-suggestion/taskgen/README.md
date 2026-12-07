# meal-suggestion generator

How tasks/meal-suggestion/use-cases/files/ were made and checked. Run from this folder with `uv run --with numpy python ...`;
gen2.py imports the task's own solver from `tasks/meal-suggestion/verifiers/meals.py`.

- `library.py`: the ingredients (per unit, converted to per 100 g on write), unit weights, components, dishes and optional garnishes.
- `gen2.py`: `write` (a case's four files), the 20 mistake variants (`mutants`: subclassed kitchens, file rewrites,
  solver flags) and `degenerate` (a mistake is degenerate when its optimum is an accepted answer).
- `search2.py <case> <seed>`: hill-climbs ratings, limits and pantry until no required variant is degenerate
  (`specs2.json` sets each case's diet, caps, limit choices and allowed exceptions); writes `best2_<case>_<seed>.json`.
- `finalize2.py <case> <result.json>`: writes the case into the task (and goals.json for 001, 002, 005), asserts the
  verifier's solver agrees, prints every variant's optimum, the degenerate list and the float-margin check.
- `final_NNN.json`: the search results the committed cases were written from. Goals for 003 and 004 are in their prompts
  (004's fiber limit was dropped from the search result; its verdict does not change).

`python finalize2.py 001 final_001.json` rewrites case 001's files exactly as committed.

## Natural files (2026-12-06)

The cases now hold what a person has: a plain-text recipe book (`recipes.md`), a nutrition list whose `measure` column
carries the label's household measure (no `units.csv`), the pantry list, and for 001, 002 and 005 a note of targets
(`dietitian.txt`, `targets.txt`, `nutritionist.txt`: diet and nutrient limits; the meal and the caps are in the prompt).
`gen2.write` and `finalize2.py` write these forms. Set `MEAL_TASK` to the task folder of a worktree to write there.

- `compare_formats.py`: the new files say exactly what the old ones in `old/use-cases/` said (`old/meals_old.py`).
- `across_cases.py`: every mistake in `gen2.mutants` changes at least one case's answer.
## Food sheet and pantry list (2026-12-06, UPDATE 8-10)

The nutrition list is now the person's food sheet (`food-sheet.csv`: label numbers per 100 g, `Price per kg` in pounds,
`Contains` in words, `Household measure`), and the pantry is a list in kitchen units (`pantry.txt`: g/kg, ml/litres,
pieces/slices; counts round down to whole pieces and liquids down to 10 ml, which keeps every use fitting as before).
The notes of targets are gone: every case's goals are in its prompt and verifier. EXPECTED did not change. With the
pantry in ml, "ml taken as grams" cancels on the pantry side, so 004's protein minimum went from 85 g to 84 g, where
that mistake finds a meal and the right answer is still No plan (found by the job's ml_search; `compare_formats.py`
describes the previous change only).

- 005's coconut milk on hand went from 590 g to 98 g (`old/final_005_old.json` is the old search result): the curry
  needs 100 ml = 97 g, so reading ml as grams (100 g) wrongly rules it out. Before, no case caught that mistake.
