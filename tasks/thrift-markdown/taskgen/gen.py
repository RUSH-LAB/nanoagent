"""Writes thrift-markdown's five cases: the shop's tagged-items export, the volunteer's day and colour of the week in
words, verifiers on the student's rules.price_line, and checks every plausible mistake changes some case:
python3 gen.py <repo>. Every case's dates move with the run: a tag date is a placeholder counted back from the run's
date, which no prompt says; each case's "today" below is the day the check here prices it on."""

import csv
import json
import shutil
import sys
from datetime import date
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/thrift-markdown"
sys.path[:0] = [str(TASK / "verifiers"), str(REPO / "benchmark")]
import shop  # noqa: E402

D = date.fromisoformat
# case: (today, colour of the week, prompt, rows: item, description, tag colour, price, days since tagged)
CASES = {
    "001": (D("2027-03-13"), "blue",
            "Morning! This week's half-off tag is blue. Can you tell me what everything on the "
            "floor rings up at today, and what needs pulling? The tagged items export from the till is attached.",
            [("1041", "Denim jacket", "Blue", "18.00", 20), ("1042", "Ceramic vase", "Green", "6.00", 14),
             ("1043", "Paperback novel", "Blue", "0.75", 3), ("1044", "Wool scarf", "Yellow", "1.90", 15),
             ("1045", "Table lamp", "Blue", "12.00", 44), ("1046", "Kids' wellies", "Pink", "4.00", 13),
             ("1047", "Postcard", "Green", "0.40", 30), ("1048", "Board game", "Yellow", "7.50", 42),
             ("1049", "Leather belt", "Blue", "5.00", 33), ("1050", "Teacup set", "Pink", "9.99", 28)]),
    "002": (D("2027-05-04"), "green",
            "We're doing a price check before opening. Green is the colour of the week. "
            "What's each item's price today, and which ones come off the floor? Export attached.",
            [("2210", "Summer dress", "Green", "11.00", 2), ("2211", "Picture frame", "Orange", "3.30", 27),
             ("2212", "Cookbook", "Green", "2.50", 40), ("2213", "Vinyl record", "Blue", "8.00", 41),
             ("2214", "Glass jug", "Green", "0.60", 16), ("2215", "Trainers", "Orange", "14.00", 43),
             ("2216", "Silk tie", "Blue", "2.10", 21), ("2217", "Jigsaw puzzle", "Green", "0.45", 30)]),
    "003": (D("2027-08-21"), "yellow",
            "colour of the week is yellow. can you price up the attached list for today and tell me what to pull?",
            [("3301", "Raincoat", "Yellow", "16.00", 9), ("3302", "Mug", "Pink", "1.50", 35),
             ("3303", "Handbag", "Yellow", "10.00", 25), ("3304", "DVD box set", "Blue", "5.70", 14),
             ("3305", "Cushion", "Yellow", "4.00", 50), ("3306", "Hardback atlas", "Pink", "0.90", 29),
             ("3307", "Hair clips", "Blue", "0.30", 20), ("3308", "Wine glasses", "Yellow", "3.15", 36),
             ("3309", "Knitted jumper", "Pink", "7.00", 0)]),
    "004": (D("2027-10-08"), "pink",
            "I'm new on the till and want to be sure I charge the right prices today. This week "
            "the pink tags are half off. Could you go through the items in the attached export and give me each "
            "price, and flag anything that should have been pulled?",
            [("4120", "Winter coat", "Pink", "24.00", 13), ("4121", "Toaster", "Green", "6.50", 28),
             ("4122", "Children's book", "Pink", "0.80", 15), ("4123", "Hiking boots", "Orange", "19.00", 42),
             ("4124", "Lampshade", "Green", "2.70", 14), ("4125", "Pink scarf", "Pink", "3.00", 41),
             ("4126", "Bead necklace", "Orange", "0.35", 45), ("4127", "Casserole dish", "Pink", "5.50", 60)]),
    "005": (D("2028-01-15"), "orange",
            "Sale day! Orange tags are this week's half price. What does each of these sell for today and what "
            "should go to the back? I've attached the till export.",
            [("5501", "Puffer jacket", "Orange", "22.00", 27), ("5502", "Board shorts", "Blue", "4.30", 27),
             ("5503", "Snow globe", "Orange", "1.10", 38), ("5504", "Cutlery set", "Yellow", "8.50", 6),
             ("5505", "Orange teapot", "Orange", "6.00", 42), ("5506", "Comic", "Blue", "0.95", 33),
             ("5507", "Desk organiser", "Yellow", "0.49", 14), ("5508", "Blanket", "Orange", "12.50", 13),
             ("5509", "Phone case", "Yellow", "2.90", 22)]),
}

VERIFIER = '''"""Use case {n} of thrift-markdown: {colour} tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("{n}", today, "{colour}")


def check(run):
    return check_prices(run, EXPECTED)
'''


def misread(rows, colour, *, stack=False, no_colour=False, inclusive_age=False, pulled_coloured_priced=False,
            half_even=False, no_floor=False, floor_all=False):
    lines = []
    for item, _, tag, price, days in rows:
        age = days + 1 if inclusive_age else days
        coloured = tag.lower() == colour and not no_colour
        pulled = age >= 42
        if pulled and not (pulled_coloured_priced and coloured):
            lines.append(f"{item} pull")
            continue
        by_age = 0 if pulled or age <= 13 else 25 if age <= 27 else 50
        by_colour = 50 if coloured else 0
        off = min(100, by_age + by_colour) if stack else max(by_age, by_colour)
        original = Decimal(price)
        cost = (original * (100 - off) / 100).quantize(Decimal("0.01"), ROUND_HALF_EVEN if half_even else ROUND_HALF_UP)
        if not no_floor and (floor_all or original >= Decimal("0.50")):
            cost = max(cost, Decimal("0.50"))
        if not floor_all and original < Decimal("0.50"):
            cost = original
        lines.append(f"{item} {cost}")
    return lines


MISTAKES = {"age and colour markdowns added": {"stack": True}, "colour of the week ignored": {"no_colour": True},
            "age counted one day more": {"inclusive_age": True},
            "a pulled item in the colour of the week priced": {"pulled_coloured_priced": True},
            "rounded half to even": {"half_even": True}, "no 0.50 minimum": {"no_floor": True},
            "items under 0.50 raised to 0.50": {"floor_all": True}}
for folder in (TASK / "use-cases/files").glob("*"):
    shutil.rmtree(folder)
for n, (today, colour, prompt, rows) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True)
    with open(folder / "tagged_items.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["Item", "Description", "Tag Colour", "Price", "Date Tagged"])
        writer.writerows([item, desc, tag, price, "{{" + f"{-days:+d}d" + "}}"]
                         for item, desc, tag, price, days in rows)
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, colour=colour), encoding="utf-8")
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
           "files": {"tagged_items.csv": f"use-cases/files/{n}/tagged_items.csv"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    expected = shop.price_lines(n, today, colour)
    assert expected == misread(rows, colour), (n, expected, misread(rows, colour))
    print(n, today.strftime("%A"), expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n, (_, colour, _, rows) in CASES.items() if misread(rows, colour, **kw) != misread(rows, colour)]
    print(f"{mistake:48} {' '.join(changed) or 'NONE'}")
    bad |= not changed
shutil.rmtree(TASK / "verifiers/__pycache__", ignore_errors=True)
sys.exit(1 if bad else 0)
