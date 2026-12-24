"""The FDA rounding rules (21 CFR 101.9(c)) as the task states them, written for the verifier apart from
the plugin's reference (src/plugin/label.py), so that a slip in either shows as a disagreement.

Each rule is a list of bands, tried in order: (upper bound, whether the bound belongs to the band, what
the band declares, the band in words). A band declares 0, a "less than" amount, or the amount to the
nearest multiple of a step, a tie going up. The % Daily Value is figured from the declared amount, a
"less than" declaration counting as 0, to the nearest whole percent, a tie going up."""

from fractions import Fraction

HALF = Fraction(1, 2)
ZERO = ("zero", 0)

CALORIES = (
    (5, False, ZERO, "under 5: 0"),
    (50, True, ("nearest", 5), "5 to 50: nearest 5"),
    (None, False, ("nearest", 10), "above 50: nearest 10"),
)
FAT = (
    (HALF, False, ZERO, "under 0.5 g: 0"),
    (5, False, ("nearest", HALF), "0.5 g to under 5 g: nearest 0.5 g"),
    (None, False, ("nearest", 1), "5 g or more: nearest 1 g"),
)
CHOLESTEROL = (
    (2, False, ZERO, "under 2 mg: 0"),
    (5, True, ("less than", 5), "2 mg to 5 mg: less than 5 mg"),
    (None, False, ("nearest", 5), "above 5 mg: nearest 5 mg"),
)
SODIUM = (
    (5, False, ZERO, "under 5 mg: 0"),
    (140, True, ("nearest", 5), "5 mg to 140 mg: nearest 5 mg"),
    (None, False, ("nearest", 10), "above 140 mg: nearest 10 mg"),
)
GRAMS = (
    (HALF, False, ZERO, "under 0.5 g: 0"),
    (1, False, ("less than", 1), "0.5 g to under 1 g: less than 1 g"),
    (None, False, ("nearest", 1), "1 g or more: nearest 1 g"),
)
SERVING = ((None, False, ("nearest", 1), "nearest 1 g"),)
# The declared rows, in the label's order, each with its rule.
ROWS = (
    ("total_fat_g", FAT),
    ("saturated_fat_g", FAT),
    ("trans_fat_g", FAT),
    ("cholesterol_mg", CHOLESTEROL),
    ("sodium_mg", SODIUM),
    ("total_carbohydrate_g", GRAMS),
    ("dietary_fiber_g", GRAMS),
    ("total_sugars_g", GRAMS),
    ("added_sugars_g", GRAMS),
    ("protein_g", GRAMS),
)
RULE = dict(ROWS)
ORDER = tuple(name for name, _ in ROWS)
DAILY_VALUES = {
    "total_fat_g": 78,
    "saturated_fat_g": 20,
    "cholesterol_mg": 300,
    "sodium_mg": 2300,
    "total_carbohydrate_g": 275,
    "dietary_fiber_g": 28,
    "added_sugars_g": 50,
}


def to_step(value, step):
    """``value`` to the nearest multiple of ``step``, a tie going up."""
    step = Fraction(step)
    whole, rest = divmod(Fraction(value), step)
    return (whole + (1 if 2 * rest >= step else 0)) * step


def band(value, rule):
    for bound, inclusive, declares, words in rule:
        if bound is None or value < bound or (inclusive and value == bound):
            return declares, words
    raise ValueError("a rule's last band has no bound")


def declare(value, rule):
    """(declared amount, less_than) for an exact amount per serving."""
    (kind, number), _ = band(value, rule)
    if kind == "zero":
        return Fraction(0), False
    if kind == "less than":
        return Fraction(number), True
    return to_step(value, number), False


def percent(nutrient, amount, less_than):
    """The % Daily Value of a declared amount, or None for a nutrient without one."""
    if nutrient not in DAILY_VALUES:
        return None
    counted = Fraction(0) if less_than else amount
    return int(to_step(counted * 100 / DAILY_VALUES[nutrient], 1))


def unit(nutrient):
    return nutrient.rsplit("_", 1)[1]


def declaration(nutrient, amount, less_than, dv):
    """A declared row in words: "2.5 g (dv 3)", "less than 1 g (dv 0)", "9 g (no dv)"."""
    shown = f"{amount.numerator}" if amount.denominator == 1 else f"{float(amount):g}"
    return f"{'less than ' if less_than else ''}{shown} {unit(nutrient)} ({'no dv' if dv is None else f'dv {dv}'})"


def panel(per_serving):
    """The label the rules declare for exact per-serving amounts (keyed grams, calories_kcal and the rows'
    nutrients): {"serving_size_g", "calories", "rows": {nutrient: {"amount", "less_than", "dv"}}}."""
    rows = {}
    for nutrient, rule in ROWS:
        amount, less_than = declare(per_serving[nutrient], rule)
        rows[nutrient] = {"amount": amount, "less_than": less_than, "dv": percent(nutrient, amount, less_than)}
    return {
        "serving_size_g": int(declare(per_serving["grams"], SERVING)[0]),
        "calories": int(declare(per_serving["calories_kcal"], CALORIES)[0]),
        "rows": rows,
    }


def rule_words(value, rule):
    """Which band an amount falls in, in words: "0.5 g to under 5 g: nearest 0.5 g"."""
    return band(value, rule)[1]
