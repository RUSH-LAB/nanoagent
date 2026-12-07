"""Writes sz-fefo-allocation's five cases: each warehouse's lot inventory export (several items), the planner's order in
words, verifiers on the student's operation.expected, and checks every plausible mistake changes some case's pick:
python3 gen.py <repo>"""

import csv
import json
import shutil
import sys
from datetime import date
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/sz-fefo-allocation"
sys.path.insert(0, str(TASK / "verifiers"))
import stock  # noqa: E402

D = date.fromisoformat
# case: (item, quantity, ship date, prompt, rows of the export: item, description, lot, received, expiry, on hand)
CASES = {
    "001": ("40213", 45, D("2027-03-12"),
            "We've got an order for 45 cases of the 500 ml saline going out on Friday the 12th. Which lots should the "
            "pickers pull, and how many from each? Our lot inventory export is attached.",
            [("40213", "Saline 0.9% 500 ml", "S2611", "2026-09-02", "2027-03-11", 50),
             ("40214", "Saline 0.9% 1000 ml", "S2650", "2026-10-11", "2027-04-30", 40),
             ("40213", "Saline 0.9% 500 ml", "S2702", "2026-11-20", "2027-03-12", 8),
             ("40213", "Saline 0.9% 500 ml", "S2698", "2026-11-14", "2027-03-12", 4),
             ("40213", "Saline 0.9% 500 ml", "S2715", "2026-12-03", "2027-04-30", 12),
             ("40213", "Saline 0.9% 500 ml", "S2709", "2026-12-01", "2027-04-30", 9),
             ("40213", "Saline 0.9% 500 ml", "S2740", "2026-10-28", "2027-06-30", 3),
             ("40213", "Saline 0.9% 500 ml", "S2720", "2026-12-09", "2027-05-31", 0),
             ("40213", "Saline 0.9% 500 ml", "S2731", "2027-01-05", "2027-05-31", 6),
             ("40214", "Saline 0.9% 1000 ml", "S2744", "2027-01-12", "2027-06-30", 25)]),
    "002": ("7731", 30, D("2027-02-03"),
            "Store 14 wants 30 cases of the Greek yogurt 500 g on Wednesday's truck (3 Feb). What do we pick? Lot "
            "export from the WMS is attached.",
            [("7731", "Greek yogurt 500 g", "Y115", "2027-01-18", "2027-02-02", 20),
             ("7732", "Greek yogurt 1 kg", "Y116", "2027-01-19", "2027-02-12", 15),
             ("7731", "Greek yogurt 500 g", "Y119", "2027-01-21", "2027-02-10", 9),
             ("7731", "Greek yogurt 500 g", "Y118", "2027-01-20", "2027-02-10", 14),
             ("7731", "Greek yogurt 500 g", "Y121", "2027-01-22", "2027-02-03", 10),
             ("7731", "Greek yogurt 500 g", "Y124", "2027-01-25", "2027-02-14", 18)]),
    "003": ("GEL-250", 12, D("2027-04-01"),
            "can we still ship 12 cases of the 250 ml hand sanitiser gel on april 1st? inventory export attached",
            [("GEL-250", "Hand sanitiser gel 250 ml", "H0388", "2026-03-30", "2027-03-31", 80),
             ("FOAM-250", "Hand sanitiser foam 250 ml", "H0401", "2026-05-14", "2027-09-30", 60),
             ("GEL-250", "Hand sanitiser gel 250 ml", "H0390", "2026-04-02", "2027-03-15", 6),
             ("GEL-500", "Hand sanitiser gel 500 ml", "H0412", "2026-06-01", "2027-11-30", 30)]),
    "004": ("PEN-3", 120, D("2027-06-07"),
            "I need to allocate 120 boxes of the 3 ml insulin pens for a hospital order shipping Monday, June 7. "
            "Can you tell me which lots to take and how many from each? The cold room's lot inventory is attached.",
            [("PEN-3", "Insulin pen 3 ml", "P5501", "2026-12-04", "2027-06-06", 40),
             ("PEN-3", "Insulin pen 3 ml", "P5520", "2027-01-15", "2027-07-31", 0),
             ("PEN-3", "Insulin pen 3 ml", "P5512", "2027-01-10", "2027-07-31", 35),
             ("PEN-3", "Insulin pen 3 ml", "P5540", "2027-01-08", "2027-09-30", 60),
             ("PEN-3", "Insulin pen 3 ml", "P5530", "2027-02-20", "2027-08-31", 50),
             ("PEN-3", "Insulin pen 3 ml", "P5528", "2027-02-18", "2027-08-31", 25),
             ("VIAL-10", "Insulin vial 10 ml", "V2210", "2027-01-30", "2027-07-15", 70)]),
    "005": ("OJ-1L", 64, D("2027-01-15"),
            "Order for 64 cases of fresh orange juice, the 1 litre cartons, going out this Friday the 15th. Which lots "
            "do I pull and will we have enough? Here's our lot export.",
            [("OJ-1L", "Orange juice fresh 1 L", "J0107", "2027-01-02", "2027-01-14", 30),
             ("OJ-1L", "Orange juice fresh 1 L", "J0112", "2027-01-07", "2027-01-18", 24),
             ("OJ-2L", "Orange juice fresh 2 L", "J0111", "2027-01-06", "2027-01-20", 40),
             ("OJ-1L", "Orange juice fresh 1 L", "J0110", "2027-01-05", "2027-01-15", 16),
             ("OJ-1L", "Orange juice fresh 1 L", "J0109", "2027-01-04", "2027-01-18", 24)]),
}

VERIFIER = '''"""Use case {n} of sz-fefo-allocation: {quantity} of item {item} shipping {ship}."""

from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("{n}", "{item}", {quantity}, date({y}, {m}, {d}))


def check(run):
    return check_pick(run, EXPECTED)
'''


def misread(rows, item, quantity, ship, *, expired=False, strict=False, file_order=False, received=False,
            zero_listed=False, every_item=False, no_short_line=False):
    lots = [r for r in rows if every_item or r[0] == item]
    ok = [r for r in lots if expired or (D(r[4]) > ship if strict else D(r[4]) >= ship)]
    if received:
        ok.sort(key=lambda r: r[3])
    elif not file_order:
        ok.sort(key=lambda r: (r[4], r[2]))
    else:
        ok.sort(key=lambda r: r[4])
    left, lines = quantity, []
    for r in ok:
        take = min(r[5], left)
        if take or (zero_listed and r[5] == 0 and left):
            lines.append(f"{r[2]} {take}")
        left -= take
    return lines if no_short_line and not left else lines + [f"Short: {left}"]


MISTAKES = {"expired lots picked": {"expired": True}, "a lot expiring on the ship day left out": {"strict": True},
            "same-expiry lots in export order": {"file_order": True}, "first received first out": {"received": True},
            "an empty lot listed with 0": {"zero_listed": True}, "every item's lots": {"every_item": True},
            "no Short line when filled": {"no_short_line": True}}
for cache in (TASK / "use-cases/files").glob("*"):
    shutil.rmtree(cache)
for n, (item, quantity, ship, prompt, rows) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True)
    with open(folder / "lot_inventory.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["Item", "Description", "Lot", "Received", "Expiry Date", "On Hand"])
        writer.writerows(rows)
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, item=item, quantity=quantity, ship=ship, y=ship.year, m=ship.month, d=ship.day), encoding="utf-8")
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
           "files": {"lot_inventory.csv": f"use-cases/files/{n}/lot_inventory.csv"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    expected = stock.pick_lines(n, item, quantity, ship)
    assert expected == misread(rows, item, quantity, ship), (n, expected)
    print(n, ship.strftime("%A"), expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n, (item, q, ship, _, rows) in CASES.items()
               if misread(rows, item, q, ship, **kw) != misread(rows, item, q, ship)]
    print(f"{mistake:42} {' '.join(changed) or 'NONE'}")
    bad |= not changed
shutil.rmtree(TASK / "verifiers/__pycache__", ignore_errors=True)
sys.exit(1 if bad else 0)
