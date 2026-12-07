"""Writes stoich-yield's use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import json
import sys
from fractions import Fraction
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import formula  # noqa: E402
import stoich  # noqa: E402
from stoich import answer  # noqa: E402

# Each case: (reactants, products, given grams, target, prompt)
CASES = {
    "001": (["C3H8", "O2"], ["CO2", "H2O"], {"C3H8": "10.0", "O2": "10.0"}, "CO2",
            "Chem homework question: 10.0 g of propane, C3H8, is burned with 10.0 g of O2, giving CO2 and H2O. Balance"
            " the equation, tell me which reactant is limiting, and what's the theoretical yield of CO2 in grams?"),
    "002": (["CuSO4·5H2O"], ["CuSO4", "H2O"], {"CuSO4·5H2O": "12.5"}, "CuSO4",
            "In lab today I heated 12.5 g of blue copper(II) sulfate pentahydrate, CuSO4·5H2O, until it turned white"
            " and all the water was driven off as H2O, leaving anhydrous CuSO4. What mass of CuSO4 should I have got in"
            " theory? Please also give the balanced equation and the limiting reagent for my report."),
    "003": (["Fe2O3", "CO"], ["Fe", "CO2"], {"Fe2O3": "250"}, "Fe",
            "A blast furnace problem from my textbook: 250 g of iron(III) oxide, Fe2O3, is reduced by carbon monoxide,"
            " CO, which is in excess, to iron metal (Fe) and CO2. Balance it and find the theoretical yield of Fe and"
            " the limiting reagent."),
    "004": (["Ca3(PO4)2", "H2SO4"], ["CaSO4", "H3PO4"], {"Ca3(PO4)2": "100", "H2SO4": "100"}, "H3PO4",
            "Phosphoric acid is made by treating phosphate rock, Ca3(PO4)2, with sulfuric acid, H2SO4, which gives"
            " CaSO4 and H3PO4. If we start with 100 g of each, what's the balanced equation, which one runs out first,"
            " and how many grams of H3PO4 can we make at most?"),
    "005": (["Cu", "AgNO3"], ["Cu(NO3)2", "Ag"], {"Cu": "3.1773", "AgNO3": "16.9874"}, "Ag",
            "We put 3.1773 g of copper wire (Cu) into a solution with 16.9874 g of silver nitrate, AgNO3, and it forms"
            " Cu(NO3)2 and silver metal, Ag. Masses are from the analytical balance. Balanced equation, limiting reagent"
            " and theoretical yield of Ag, please."),
}

for case, (reactants, products, given, target, prompt) in CASES.items():
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}, indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of stoich-yield: {" + ".join(reactants)} to {" + ".join(products)}, yield of {target}."""\n\n'
        "from stoich import answer, check_answer\n\n"
        "# The reaction, masses and target the prompt states.\n"
        f"EXPECTED = answer({reactants!r}, {products!r}, {given!r}, {target!r})\n\n\n"
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(reactants, products, given, target))


def exact_yield(reactants, products, given, target):
    left = [formula.parse(t) for t in reactants]
    right = [formula.parse(t) for t in products]
    coefficients = stoich.balance(left, right)
    c = dict(zip(reactants, coefficients))
    smallest = min(Fraction(g) / formula.molar_mass(formula.parse(n)) / c[n] for n, g in given.items())
    return float(smallest * coefficients[len(reactants) + products.index(target)] * formula.molar_mass(right[products.index(target)]))


for case, args in CASES.items():
    value = exact_yield(*args[:4]) * 100
    assert abs(value - round(value)) < 0.45, (case, value)


def changes(label, mistake):
    found = [case for case, args in CASES.items() if mistake(*args[:4]) != answer(*args[:4])]
    assert found, label
    print(f"{label}: changes cases {found}")


def with_table(weights):
    def run(*args):
        saved = formula.table
        formula.table = lambda: {**saved(), **weights}
        try:
            return answer(*args)
        finally:
            formula.table = saved
    return run


def moles_not_extents(reactants, products, given, target):
    lines = answer(reactants, products, given, target)
    moles = {n: Fraction(g) / formula.molar_mass(formula.parse(n)) for n, g in given.items()}
    least = min(moles.values())
    lines[1] = f"Limiting: {', '.join(n for n in reactants if moles.get(n) == least)}"
    return lines


def no_hydrate_water(reactants, products, given, target):
    saved = stoich.molar_mass
    stoich.molar_mass = lambda f: saved(formula.parse(f.normalized.split("*")[0]))
    try:
        return answer(reactants, products, given, target)
    finally:
        stoich.molar_mass = saved


def first_of_tie(*args):
    lines = answer(*args)
    lines[1] = lines[1].split(",")[0]
    return lines


def no_ratio(reactants, products, given, target):
    lines = answer(reactants, products, given, target)
    coefficients = stoich.balance([formula.parse(t) for t in reactants], [formula.parse(t) for t in products])
    c = dict(zip(reactants, coefficients))
    smallest = min(Fraction(g) / formula.molar_mass(formula.parse(n)) / c[n] for n, g in given.items())
    lines[2] = f"Yield: {float(smallest * formula.molar_mass(formula.parse(target))):.2f} g"
    return lines


changes("whole-number atomic weights", with_table({"H": "1", "C": "12", "O": "16", "S": "32", "Ca": "40", "P": "31",
                                                    "Fe": "56", "Cu": "64", "Ag": "108", "N": "14"}))
changes("older atomic weights (H 1.00794, Cu 63.55, S 32.065)", with_table({"H": "1.00794", "Cu": "63.55", "S": "32.065"}))
changes("limiting by moles, not moles per coefficient", moles_not_extents)
changes("hydrate water left out of the molar mass", no_hydrate_water)
changes("only one reactant named on a tie", first_of_tie)
changes("yield without the coefficient ratio", no_ratio)
