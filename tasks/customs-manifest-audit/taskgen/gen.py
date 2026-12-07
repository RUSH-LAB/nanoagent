"""Writes customs-manifest-audit's starting files from the student's planted manifests (plugin.manifest.build_case)
and checks in code that every plausible mistake changes some case's answer. Run from the worktree with python3."""

import csv
import importlib
import io
import sys
from fractions import Fraction
from math import floor
from pathlib import Path

HERE = Path(__file__).parent
SUBMISSION = Path.cwd() / "submissions/customs-manifest-audit"
TASK = Path.cwd() / "tasks/customs-manifest-audit"
sys.path[:0] = [str(HERE), str(SUBMISSION), str(SUBMISSION / "src")]
from plugin.manifest import build_case  # noqa: E402

sys.path[:3] = []
for name in [n for n in sys.modules if n == "contract" or n.startswith(("verifier", "rules"))]:
    del sys.modules[name]
sys.path.insert(0, str(TASK / "verifiers"))
import customs  # noqa: E402

DESCRIPTIONS = {
    ("textile", "cotton"): "Cotton poplin fabric, bolts",
    ("textile", "silk"): "Silk scarves, printed",
    ("textile", "wool"): "Merino wool yarn, cones",
    ("machinery", "steel"): "Steel gear assemblies",
    ("machinery", "aluminum"): "Aluminium pump housings",
    ("chemical", "solvent"): "Industrial solvent, 200 l drums",
    ("chemical", "resin"): "Epoxy resin, two-part kits",
    ("medical", "glass"): "Borosilicate glass vials",
    ("medical", "polymer"): "Polymer catheter sets",
}
# case: (seed, de minimis override: None keeps the student's threshold, "waive" puts it between the charged lines'
# declared total and every line's declared total, so it waives the duty only when embargoed lines are left out)
CASES = {"001": (12345, None), "002": (2718, None), "003": (31415, None), "004": (777, "waive"), "005": (4242, None)}


def money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def percent(bp):
    text = f"{bp // 100}.{bp % 100:02d}".rstrip("0").rstrip(".")
    return text


def threshold(case, override):
    if override is None:
        return case.de_minimis_cents
    charged = sum(line.declared_value_cents for line in case.lines if line.origin not in case.embargoed_origins)
    every = sum(line.declared_value_cents for line in case.lines)
    assert charged < every
    return (charged + every) // 2


def write():
    for number, (seed, override) in CASES.items():
        case = build_case(seed)
        folder = TASK / "use-cases/files" / number
        folder.mkdir(parents=True, exist_ok=True)
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\r\n")
        writer.writerow(["Line", "Description", "Category", "Material", "HS code (declared)", "Declared value (USD)", "Net weight (kg)", "Origin", "Import licence no."])
        for index, line in enumerate(case.lines):
            licence = f"IL-2025-{(seed * 7 + index * 131) % 9000 + 1000}" if line.has_license else ""
            writer.writerow(
                [line.line_id, DESCRIPTIONS[line.category, line.material], line.category, line.material, line.declared_hs, money(line.declared_value_cents),
                 f"{line.weight_grams // 1000}.{line.weight_grams % 1000:03d}", line.origin, licence]
            )
        (folder / "manifest.csv").write_text(out.getvalue(), encoding="utf-8")
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\r\n")
        writer.writerow(["Category", "Material", "HS code", "Duty rate (%)", "Minimum value (USD per kg)"])
        for rule in sorted(case.rules, key=lambda rule: rule.hs_code):
            writer.writerow([rule.category, rule.material, rule.hs_code, percent(rule.duty_bp), money(rule.floor_cents_per_kg)])
        (folder / "tariff_schedule.csv").write_text(out.getvalue(), encoding="utf-8")
        limit = threshold(case, override)
        licensed = " and ".join(case.license_categories)
        embargoed = " and ".join(case.embargoed_origins)
        surcharges = "\n".join(f"   {item.origin}: an additional {percent(item.surcharge_bp)} percentage points" for item in case.surcharges)
        (folder / "trade_measures.txt").write_text(
            f"""CUSTOMS NOTICE 2025/14 - TRADE MEASURES IN FORCE

1. Licensing
   An import licence is required for all {licensed} goods.

2. Prohibitions
   Imports originating in {embargoed} are prohibited.

3. Additional duties
   Goods originating in the following countries pay, on top of the duty rate in the tariff schedule:
{surcharges}

4. De minimis
   A shipment with a total declared value of {limit // 100:,}.{limit % 100:02d} USD or less is free of duty.
""",
            encoding="utf-8",
        )


# ---- mistakes ----------------------------------------------------------------------------------------------------
HALF = Fraction(1, 2)


def half_up(value):
    return floor(value + HALF)


def audit_with(built, declared_code=False, declared_value=False, charge_embargoed=False, de_minimis_all=False, no_surcharge=False,
               round_total=False, floor_inclusive=False, embargo_only=False, floor_kg_whole=False):
    rules = {(rule.category, rule.material): rule for rule in built.rules}
    by_code = {rule.hs_code: rule for rule in built.rules}
    extra = {item.origin: item.surcharge_bp for item in built.surcharges}
    findings, duties, declared = {}, [], 0
    for line in built.lines:
        rule = rules[line.category, line.material]
        weight = Fraction(line.weight_grams // 1000 if floor_kg_whole else line.weight_grams, 1 if floor_kg_whole else 1000)
        minimum = half_up(Fraction(rule.floor_cents_per_kg) * weight)
        embargoed = line.origin in built.embargoed_origins
        marks = {
            "WRONG_HS": line.declared_hs != rule.hs_code,
            "MISSING_LICENSE": line.category in built.license_categories and not line.has_license,
            "UNDERVALUED": line.declared_value_cents <= minimum if floor_inclusive else line.declared_value_cents < minimum,
            "EMBARGOED_ORIGIN": embargoed,
        }
        if embargo_only and embargoed:
            marks = {"EMBARGOED_ORIGIN": True}
        flagged = [name for name, hit in marks.items() if hit]
        if flagged:
            findings[line.line_id] = flagged
        if de_minimis_all or not embargoed:
            declared += line.declared_value_cents
        if charge_embargoed or not embargoed:
            code_rule = by_code.get(line.declared_hs, rule) if declared_code else rule
            rate = code_rule.duty_bp + (0 if no_surcharge else extra.get(line.origin, 0))
            value = line.declared_value_cents if declared_value else max(line.declared_value_cents, minimum)
            duties.append(Fraction(value * rate, 10_000))
    total = half_up(sum(duties)) if round_total else sum(half_up(duty) for duty in duties)
    total = 0 if declared <= built.de_minimis_cents else total
    lines = [f"{line.line_id}: " + ", ".join(customs.NAMES[n] for n in customs.ORDER if n in findings[line.line_id]) for line in built.lines if line.line_id in findings]
    return lines + [f"Total duty: {money(total)}"]


MISTAKES = {
    "rate of the declared HS code": {"declared_code": True},
    "duty on the declared value of an undervalued line": {"declared_value": True},
    "embargoed lines charged": {"charge_embargoed": True},
    "de minimis over every line, embargoed included": {"de_minimis_all": True},
    "surcharges left out": {"no_surcharge": True},
    "rounded once on the total": {"round_total": True},
    "value exactly at the minimum counted as undervalued": {"floor_inclusive": True},
    "an embargoed line flagged only as embargoed": {"embargo_only": True},
    "minimum value from whole kilograms": {"floor_kg_whole": True},
}


def report():
    failed = []
    right = {number: importlib.import_module(f"verifier_{number}").EXPECTED for number in CASES}
    for number, lines in right.items():
        assert audit_with(customs.case(TASK / "use-cases/files" / number)) == lines
        print(number, *lines, sep="\n  ")
    for name, flags in MISTAKES.items():
        changed = [number for number in CASES if audit_with(customs.case(TASK / "use-cases/files" / number), **flags) != right[number]]
        print(f"{name}: changes {changed}")
        failed += [] if changed else [name]
    assert not failed, failed


if __name__ == "__main__":
    write()
    report()
