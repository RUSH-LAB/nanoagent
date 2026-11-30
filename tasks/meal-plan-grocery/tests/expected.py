"""Expected answers, derived by hand from the README's rules before any code ran. Never generate these."""

from __future__ import annotations

WEEKS = {
    # pancakes for 6 (serves 4: x1.5), omelette for 1, tomato soup for 0 (ignored, with the pantry's tomato).
    # flour 2.25 cup = 562.5 ml -> 563. milk 468.75 + 30 = 498.75 ml, pantry 0.5 l = 500: covered.
    # egg 3 + 3 = 6, pantry 6: exactly covered. sugar 3 tbsp = 45 ml, whole. butter 45 g.
    # oil 1.5 tbsp + 2 tsp = 22.5 + 10 = 32.5 ml, pantry 1.5 tsp = 7.5 ml -> 25 (rounding first would give 26).
    # cheese 1 oz = 28.349523125 g, pantry 20 g -> 8.349523125 -> 9. rice: no meal needs it.
    "week-1.json": (
        {"butter": ("45", "g"), "cheese": ("9", "g"), "flour": ("563", "ml"), "oil": ("25", "ml"), "sugar": ("45", "ml")},
        {},
    ),
    # custard for 2, pancakes for 2 (x0.5 each), lentil stew for 1 (serves 2: x0.5).
    # flour 187.5 ml -> 188. milk 250 + 156.25 = 406.25, pantry " Milk " 1 cup = 250 -> 156.25 -> 157.
    # oil 7.5 ml -> 8. stock 250 ml. onion 1 count, whole. carrot 1.5 -> 2 ("carrots" in the pantry is not carrot).
    # lentil 75 g, pantry 0.25 kg = 250 g: covered. egg 75 g and 1 count: flagged. sugar 15 ml and 40 g: flagged.
    # butter 15 g needed, the pantry holds 1 count: flagged.
    "week-2.json": (
        {
            "carrot": ("2", "count"),
            "flour": ("188", "ml"),
            "milk": ("157", "ml"),
            "oil": ("8", "ml"),
            "onion": ("1", "count"),
            "stock": ("250", "ml"),
        },
        {
            "butter": ({"g": "15"}, {"count": "1"}),
            "egg": ({"g": "75", "count": "1"}, {}),
            "sugar": ({"ml": "15", "g": "40"}, {}),
        },
    ),
}


def answer(week: str) -> dict:
    """The right submission for ``week``, as JSON."""
    items, flags = WEEKS[week]
    return {
        "week": week,
        "items": [{"ingredient": n, "amount": a, "unit": u} for n, (a, u) in items.items()],
        "flags": [
            {
                "ingredient": n,
                "needed": [{"amount": a, "unit": u} for u, a in needed.items()],
                "pantry": [{"amount": a, "unit": u} for u, a in pantry.items()],
            }
            for n, (needed, pantry) in flags.items()
        ],
    }


def entries(items, flags) -> tuple[dict, dict]:
    """Items and flags (contract instances) in this file's form."""
    return (
        {item.ingredient: (item.amount, item.unit.value) for item in items},
        {
            flag.ingredient: ({a.unit.value: a.amount for a in flag.needed}, {a.unit.value: a.amount for a in flag.pantry})
            for flag in flags
        },
    )
