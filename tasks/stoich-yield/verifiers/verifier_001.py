"""Use case 001 of stoich-yield: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/stoich-yield/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'reactants': ['C3H8', 'O2'],
                 'products': ['CO2', 'H2O'],
                 'reactant_coefficients': [1, 5],
                 'product_coefficients': [3, 4],
                 'limiting': ['O2'],
                 'theoretical_yield_g': 8.2522,
                 'path': 'worksheets/CO2-from-C3H8-O2-1230fe3974.json'},
 'worksheets/CO2-from-C3H8-O2-1230fe3974.json': {'reactants': ['C3H8', 'O2'],
                                                 'products': ['CO2', 'H2O'],
                                                 'reactant_coefficients': [1, 5],
                                                 'product_coefficients': [3, 4],
                                                 'limiting': ['O2'],
                                                 'theoretical_yield_g': 8.2522,
                                                 'path': 'worksheets/CO2-from-C3H8-O2-1230fe3974.json'}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import math
    from pathlib import Path
    from fractions import Fraction

    def fail(reason):
        return {"correct": False, "reason": reason}

    expected_path = "worksheets/CO2-from-C3H8-O2-1230fe3974.json"

    try:
        text = (Path(workspace) / "answer.json").read_text(encoding="utf-8")
    except FileNotFoundError:
        return fail("answer.json is missing")
    except OSError as exc:
        return fail(f"answer.json cannot be read: {exc}")

    try:
        data = json.loads(text)
    except (ValueError, RecursionError):
        return fail("answer.json is not JSON")

    if not isinstance(data, dict):
        return fail("answer.json is not a JSON object")
    if "refused" in data:
        return fail("answer.json refuses the task")

    required_keys = [
        "reactants",
        "products",
        "reactant_coefficients",
        "product_coefficients",
        "limiting",
        "theoretical_yield_g",
        "path",
    ]
    missing = [key for key in required_keys if key not in data]
    if missing:
        return fail(f"answer.json is missing keys: {', '.join(missing)}")
    extras = [key for key in data if key not in required_keys]
    if extras:
        return fail(f"answer.json has extra keys: {', '.join(extras)}")

    if data["reactants"] != ["C3H8", "O2"]:
        return fail(f"reactants must be ['C3H8', 'O2'], not {data['reactants']!r}")
    if data["products"] != ["CO2", "H2O"]:
        return fail(f"products must be ['CO2', 'H2O'], not {data['products']!r}")
    if data["path"] != expected_path:
        return fail(f"path must be {expected_path!r}, not {data['path']!r}")

    worksheet_file = Path(workspace, expected_path)
    if not worksheet_file.is_file():
        return fail(f"worksheet file is missing at {expected_path}")
    try:
        saved_text = worksheet_file.read_text(encoding="utf-8")
    except OSError as exc:
        return fail(f"worksheet file at {expected_path} cannot be read: {exc}")
    try:
        saved = json.loads(saved_text)
    except (ValueError, RecursionError):
        return fail(f"worksheet file at {expected_path} is not JSON")
    if not isinstance(saved, dict):
        return fail(f"worksheet file at {expected_path} is not a JSON object")

    differ = []
    for key in sorted(set(data) | set(saved)):
        if key not in data or key not in saved or data[key] != saved[key]:
            differ.append(key)
    if differ:
        return fail(f"worksheet file differs from answer.json in: {', '.join(differ)}")

    def int_list(value, length):
        return (
            isinstance(value, list)
            and len(value) == length
            and all(isinstance(item, int) and not isinstance(item, bool) for item in value)
        )

    if not int_list(data["reactant_coefficients"], 2) or data["reactant_coefficients"] != [1, 5]:
        return fail(f"reactant_coefficients must be [1, 5], not {data['reactant_coefficients']!r}")
    if not int_list(data["product_coefficients"], 2) or data["product_coefficients"] != [3, 4]:
        return fail(f"product_coefficients must be [3, 4], not {data['product_coefficients']!r}")

    grams = Fraction("10.0")
    mm_c3h8 = Fraction("44.097")
    mm_o2 = Fraction("31.998")
    mm_co2 = Fraction("44.009")

    extents = {
        "C3H8": grams / mm_c3h8 / 1,
        "O2": grams / mm_o2 / 5,
    }
    smallest_extent = min(extents.values())
    expected_limiting = [name for name in ("C3H8", "O2") if extents[name] == smallest_extent]

    if data["limiting"] != expected_limiting:
        return fail(f"limiting must be {expected_limiting}, not {data['limiting']!r}")

    exact_yield = smallest_extent * 3 * mm_co2

    reported = data["theoretical_yield_g"]
    if isinstance(reported, bool) or not isinstance(reported, (int, float)):
        return fail("theoretical_yield_g must be a number")
    try:
        finite = math.isfinite(reported)
    except OverflowError:
        finite = False
    if not finite or reported <= 0:
        return fail("theoretical_yield_g must be a positive finite number")

    difference = abs(Fraction(repr(reported)) - exact_yield)
    if difference > exact_yield / 1000:
        percent = float(difference / exact_yield * 100)
        return fail(
            f"theoretical_yield_g {reported!r} g is {percent:.3f}% from the exact yield "
            f"{float(exact_yield)!r} g; at most 0.1% is accepted"
        )

    return {"correct": True, "reason": "answer is correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
