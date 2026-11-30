import json
from pathlib import Path

from contract import InspectDinnerOutput, Oven, Recipe, Step, Transition

# The page imports this same JSON literal as a static module under its network CSP.
_SOURCE = Path(__file__).resolve().parents[1] / "ui" / "presets.js"
_DATA = json.loads(_SOURCE.read_text(encoding="utf-8").removeprefix("export default "))
MENUS = tuple((key, json.dumps(menu["recipes"])) for key, menu in _DATA["menus"].items())
KITCHENS = tuple((key, json.dumps(kitchen)) for key, kitchen in _DATA["kitchens"].items())
TRANSITIONS = json.dumps(_DATA["transitions"])
WINDOW = _DATA["window_minutes"]
del _DATA


def constraints(value):
    kitchen = json.loads(dict(KITCHENS)[value.kitchen_id])
    recipes = json.loads(dict(MENUS)[value.menu_id])
    return InspectDinnerOutput(
        recipes=[Recipe(**{**recipe, "steps": [Step(**step) for step in recipe["steps"]]}) for recipe in recipes],
        ovens=[Oven(**oven) for oven in kitchen["ovens"]],
        burners=kitchen["burners"],
        transitions=[Transition(**transition) for transition in json.loads(TRANSITIONS)],
        earliest_minute=max(0, value.serving_minute - WINDOW),
        serving_minute=value.serving_minute,
    )
