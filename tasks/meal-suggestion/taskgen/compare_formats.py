"""The rewritten case files (recipes.md, measures in ingredients.csv, notes of targets) say exactly what the old ones
(recipes.json, units.csv, goals.json) said: same nutrition, weights, pantry, recipes and goals, same optimal plans."""

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
TASK = Path(os.environ["MEAL_TASK"])
sys.path.insert(0, str(HERE / "old"))
sys.path.insert(0, str(TASK / "verifiers"))
import meals  # noqa: E402
import meals_old  # noqa: E402

NOTES = {"001": "dietitian.txt", "002": "targets.txt", "005": "nutritionist.txt"}
for case in ["001", "002", "003", "004", "005"]:
    old, new = meals_old.Kitchen(HERE / "old/use-cases/files" / case), meals.Kitchen(TASK / "use-cases/files" / case)
    assert old.ingredients == new.ingredients, case
    assert old.pantry == new.pantry, case
    assert old.grams == new.grams and old.uses == new.uses and old.order == new.order, case
    for name, recipe in old.recipes.items():
        for key in ["kind", "meals", "rating", "makes"]:
            assert recipe.get(key) == new.recipes[name].get(key), (case, name, key)
    assert list(old.recipes) == list(new.recipes), case
    if case in NOTES:
        goals = json.loads((HERE / "old/use-cases/files" / case / "goals.json").read_text())
        assert meals.targets(TASK / "use-cases/files" / case / NOTES[case]) == {"diet": goals["diet"], "nutrients": goals["nutrients"]}, case
    print(case, "same data")
