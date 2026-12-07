"""Writes tonylexfi-budget-portfolio's vendor sheets, use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import random
import sys
from itertools import combinations
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import rules  # noqa: E402
from vendors import FILES, answer, sheet  # noqa: E402

V = tuple  # (vendor, annual cost, score, covers, approved)
ONE = [
    V(("Northwind Demand Signals", 6000, 10, ["demand", "labor"], True)),
    V(("Pallet Analytics", 4000, 7, ["freight"], True)),
    V(("Harbor & Rail Data", 5000, 9, ["demand", "freight"], True)),
    V(("WageWatch", 3000, 5, ["labor"], True)),
    V(("Basket Insights", 2000, 4, ["demand"], True)),
    V(("FreightPulse", 1000, 20, ["labor", "freight"], False)),
    V(("CrewMetrics", 4000, 7, ["labor", "freight"], True)),
]
THREE = [
    V(("Andes Retail Panel", 9000, 8, ["South America"], True)),
    V(("EuroShelf", 7000, 7, ["Europe"], True)),
    V(("Sahel Market Watch", 6000, 6, ["Africa"], True)),
    V(("Pacific Basket", 8000, 9, ["Asia", "Oceania"], True)),
    V(("GlobalScan", 12000, 15, ["Europe", "Africa", "South America"], False)),
]
FIVE = [
    V(("Ledgerline", 2500, 6, ["payments"], True)),
    V(("Crumb Data", 1500, 3, ["web traffic"], True)),
    V(("Tally Point", 3000, 7, ["payments", "returns"], True)),
    V(("ReturnLoop", 2000, 4, ["returns"], True)),
    V(("Clickstream Co", 2500, 5, ["web traffic"], True)),
    V(("Bundle Metrics", 4000, 6, ["web traffic", "returns"], True)),
]


def told(vendors):
    def money(n):
        return f"${n:,}"
    return "\n".join(f"{name}: {money(cost)} a year, score {score}, covers {' and '.join(covers)}"
                     + ("" if ok else ", legal hasn't approved them yet") for name, cost, score, covers, ok in vendors)


NAMES = ["Atlas Freight Data", "Beacon Labor Stats", "Cargo Lens", "Dockside Metrics", "Ember Analytics",
         "Fathom Supply", "Granary Signals", "Harbor & Rail Data", "Ironclad Trade", "Juniper Panels",
         "Keel Logistics Data", "Lumen Retail", "Meridian Prices", "Nimbus Weather Feed", "Orchard Insights",
         "Pallet Analytics", "Quarry Indices", "Ridgeway Demand"]


def random_sheet(rng, needs, count):
    rows = []
    for name in sorted(rng.sample(NAMES, count)):
        covers = rng.sample(needs, rng.choice([1, 1, 2, 2, 3]))
        rows.append(V((name, rng.choice(range(1500, 9001, 500)), rng.randint(2, 12), covers, rng.random() > 0.2)))
    return rows


def write_sheet(case, name, rows):
    (FILES / case).mkdir(parents=True, exist_ok=True)
    with (FILES / case / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Vendor", "Annual cost (USD)", "Team score", "Covers", "Legal approved", "Contact"])
        for vendor, cost, score, covers, ok in rows:
            writer.writerow([vendor, f"{cost:,}", score, "; ".join(covers), "Yes" if ok else "Pending",
                             vendor.split()[0].lower().replace("&", "") + "@example.com"])


def options(vendors, budget, most, needs):
    ok = sorted([v for v in vendors if v[4]])
    found = []
    for size in range(1, most + 1):
        for subset in combinations(ok, size):
            if sum(v[1] for v in subset) <= budget and set(needs) <= {t for v in subset for t in v[3]}:
                found.append((sum(v[2] for v in subset), sum(v[1] for v in subset), [v[0] for v in subset]))
    return found


def tie_kind(vendors, budget, most, needs):
    found = options(vendors, budget, most, needs)
    top = max(f[0] for f in found)
    best = [f for f in found if f[0] == top]
    cheapest = min(f[1] for f in best)
    return len(best) > 1, len([f for f in best if f[1] == cheapest]) > 1


NEEDS2 = ["demand", "labor", "freight", "prices"]
for seed in range(100000):
    rng = random.Random(seed)
    rows = random_sheet(rng, NEEDS2, 14)
    if options(rows, 15000, 3, NEEDS2) and tie_kind(rows, 15000, 3, NEEDS2) == (True, False):
        break
write_sheet("002", "vendor_shortlist.csv", rows)
NEEDS4 = ["demand", "freight", "weather"]
for seed in range(100000):
    rng = random.Random(500000 + seed)
    rows = random_sheet(rng, NEEDS4, 12)
    if options(rows, 12000, 2, NEEDS4) and tie_kind(rows, 12000, 2, NEEDS4) == (True, True):
        break
write_sheet("004", "data_vendors_export.csv", rows)

CASES = {
    "001": (ONE, 10000, 3, ["demand", "labor", "freight"],
            "We're buying data feeds for the supply chain dashboard and need demand, labor and freight covered. The"
            " budget is $10,000 a year and procurement caps us at 3 vendors. Here's the shortlist with the team's"
            " scores:\n\n" + told(ONE) + "\n\nWhich vendors should we sign with?"),
    "002": ("vendor_shortlist.csv", 15000, 3, NEEDS2,
            "Attached is the vendor shortlist from our procurement tool, with each vendor's annual cost, the score our"
            " analysts gave it and what it covers. We need demand, labor, freight and prices data, have $15,000 a year"
            " and can onboard at most 3 vendors. What's the best set to buy?"),
    "003": (THREE, 25000, 3, ["Europe", "Asia", "Africa", "South America"],
            "Our consumer research group wants retail panel data for Europe, Asia, Africa and South America. Budget is"
            " $25,000 and we can manage 3 contracts at most. Options:\n\n" + told(THREE) + "\n\nWhat should we buy?"),
    "004": ("data_vendors_export.csv", 12000, 2, NEEDS4,
            "Can you pick our data vendors for next year? The export from the vendor tracker is attached. We need"
            " demand, freight and weather data, the budget is $12,000 and finance only wants 2 contracts."),
    "005": (FIVE, 7500, 3, ["payments", "web traffic", "returns"],
            "For the ecommerce analytics project we need payments, web traffic and returns data. We have $7,500 for"
            " the year and want no more than 3 suppliers. The candidates and our scores:\n\n" + told(FIVE)
            + "\n\nWhich combination gives us the most?"),
}

inputs = {}
for case, (source, budget, most, needs, prompt) in CASES.items():
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if isinstance(source, str):
        use["files"] = {source: f"use-cases/files/{case}/{source}"}
        vendors = sheet(case, source)
        body = (f'VENDORS = sheet("{case}", "{source}")\n# The budget, vendor limit and needs the prompt states.\n'
                f"EXPECTED = answer(VENDORS, {budget}, {most}, {needs!r})\n")
        names = "answer, check_answer, sheet"
    else:
        vendors = source
        body = ("# The vendors, budget, vendor limit and needs the prompt states: (vendor, annual cost, score, covers,"
                " legal approved).\nVENDORS = [\n" + "".join(f"    {v!r},\n" for v in vendors) + "]\n"
                f"EXPECTED = answer(VENDORS, {budget}, {most}, {needs!r})\n")
        names = "answer, check_answer"
    inputs[case] = (vendors, budget, most, needs)
    (task / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of tonylexfi-budget-portfolio: the best set of vendors under the limits."""\n\n'
        f"from vendors import {names}\n\n{body}\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(*inputs[case]))
assert answer(*inputs["003"])[0] == "Vendors: none"


def changes(label, mistake):
    found = [case for case, args in inputs.items() if mistake(*args) != answer(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


def best_by(key):
    def run(vendors, budget, most, needs, approved_only=True, limit=True, inclusive=True):
        pool = sorted(v for v in vendors if v[4] or not approved_only)
        found = []
        for size in range(1, (most if limit else len(pool)) + 1):
            for subset in combinations(pool, size):
                cost = sum(v[1] for v in subset)
                if (cost <= budget if inclusive else cost < budget) and set(needs) <= {t for v in subset for t in v[3]}:
                    found.append((sum(v[2] for v in subset), cost, [v[0] for v in subset]))
        if not found:
            return ["Vendors: none", "Cost: 0", "Score: 0"]
        value, cost, names = min(found, key=key)
        return [f"Vendors: {', '.join(names)}", f"Cost: {cost}", f"Score: {value}"]
    return run


right = best_by(lambda f: (-f[0], f[1], f[2]))
for case, args in inputs.items():
    assert right(*args) == answer(*args), case
changes("unapproved vendors used", lambda *a: right(*a, approved_only=False))
changes("vendor limit ignored", lambda *a: right(*a, limit=False))
changes("cost equal to the budget left out", lambda *a: right(*a, inclusive=False))
changes("score ties not broken by the lower cost", best_by(lambda f: (-f[0], f[2])))
changes("cost ties broken by the later names", best_by(lambda f: (-f[0], f[1], [[-ord(c) for c in n] for n in f[2]])))
changes("best score per dollar", best_by(lambda f: (-f[0] / f[1], f[2])))
assert rules.expected  # the student's solver is what answer() calls
