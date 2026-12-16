"""What every parcel-postage verifier checks: the final reply's last <answer> block holds one "<order> <total>" or
"<order> <status>" line per parcel, in order, as SKILL.md states. The rules are the student's
(submissions/parcel-postage/verifier/checks.py, expected), with the prices and zones read from the case's prices.csv
and zone_chart.csv instead of the student's data.py."""

import csv
import json
import re
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
NUMBER = re.compile(r"^[0-9]+(\.[0-9]+)?$")
ZIP_CODE = re.compile(r"^([0-9]{5})(-[0-9]{4})?$")
MAX_WEIGHT, MAX_SIZE, OVERSIZED_SIZE = Decimal(70), Decimal(130), Decimal(108)
DIMENSIONAL_VOLUME, DIVISOR = Decimal(1728), Decimal(139)
LONG, VERY_LONG, LARGE_VOLUME = Decimal(22), Decimal(30), Decimal(3456)
FEES = {"length_over_22_in": Decimal("4.50"), "length_over_30_in": Decimal("10.00"), "volume_over_2_cu_ft": Decimal("21.00")}
UNDER_1_LB = "USPS Ground Advantage (< 16 oz.)"


def read_prices(case):
    """The tiers, lightest first, as (most pounds, {zone: price}), and {zone: oversized price}."""
    with open(FILES / case / "prices.csv", newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))[1:]
    tiers, oversized = [], {}
    for weight, *cells in rows:
        prices = {zone: Decimal(cell) for zone, cell in zip(range(1, 10), cells)}
        if weight == "Oversized":
            oversized = prices
        else:
            most = Decimal(weight.removesuffix(" oz")) / 16 if weight.endswith(" oz") else Decimal(weight)
            tiers.append((most, prices))
    return tiers, oversized


def orders(case, name, columns=("Order", "Ship to ZIP", "Weight (lb)", "Length (in)", "Width (in)", "Height (in)")):
    """Each parcel of the case's order file, as its cells name it: order, ship-to ZIP, weight in pounds, then the three
    sides in inches, read from ``columns`` of the file, in the file's order."""
    with open(FILES / case / name, newline="", encoding="utf-8") as handle:
        return [[row[column] for column in columns] for row in csv.DictReader(handle)]


def span(written):
    first, _, last = written.partition("---")
    return int(first), int(last or first)


def zones(case, destination):
    """(zone for 1 pound or more, zone for under 1 pound) to 5-digit destination, or None when the chart gives none."""
    heavy = None
    exceptions = []
    with open(FILES / case / "zone_chart.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            zone = int(row["Zone"].rstrip("*+"))
            first, last = span(row["ZIP Codes"])
            if len(row["ZIP Codes"].partition("---")[0]) == 3:
                if first <= int(destination[:3]) <= last:
                    heavy = zone
            elif row["Mail Service"] != "Priority Mail service":
                exceptions.append((first, last, zone, row["Mail Service"] == UNDER_1_LB))
    if heavy is None:
        return None
    light = heavy
    for first, last, zone, under_1_lb in exceptions:
        if first <= int(destination) <= last:
            light = zone
            if not under_1_lb:
                heavy = zone
    return heavy, light


def number(text):
    plain = text.strip()
    return Decimal(plain) if NUMBER.fullmatch(plain) and Decimal(plain) != 0 else None


def zip_code(text):
    found = ZIP_CODE.fullmatch(text.strip())
    return found.group(1) if found else None


def whole(value, rounding):
    return value.to_integral_value(rounding=rounding)


def line(case, origin, parcel):
    """The student's expected(), as this parcel's answer line: its total, or the status that stops it."""
    order, destination, weight, *sides = parcel
    pounds, sides = number(weight), [number(side) for side in sides]
    if pounds is None or None in sides:
        return f"{order} invalid_parcel"
    if zip_code(origin) is None or zip_code(destination) is None:
        return f"{order} invalid_zip"
    pair = zones(case, zip_code(destination))
    if pair is None:
        return f"{order} no_zone"
    if pounds > MAX_WEIGHT:
        return f"{order} too_heavy"
    length, *others = sorted(sides, reverse=True)
    size = length + 2 * sum(others)
    if size > MAX_SIZE:
        return f"{order} too_large"
    zone = pair[1] if pounds < 1 else pair[0]
    tiers, oversized = read_prices(case)
    if size > OVERSIZED_SIZE:
        return f"{order} {oversized[zone]}"
    volume = whole(sides[0], ROUND_CEILING) * whole(sides[1], ROUND_CEILING) * whole(sides[2], ROUND_CEILING)
    dimensional = min(whole(volume / DIVISOR, ROUND_CEILING), MAX_WEIGHT) if volume > DIMENSIONAL_VOLUME else 0
    billed = max(pounds, dimensional)
    total = next(prices[zone] for most, prices in tiers if most >= billed)
    if length > VERY_LONG:
        total += FEES["length_over_30_in"]
    elif length > LONG:
        total += FEES["length_over_22_in"]
    rounded = [whole(side, ROUND_HALF_UP) for side in sides]
    if rounded[0] * rounded[1] * rounded[2] > LARGE_VOLUME:
        total += FEES["volume_over_2_cu_ft"]
    return f"{order} {total}"


def answer(case, origin, parcels):
    """EXPECTED: one line per parcel, in the order given."""
    return [line(case, origin, parcel) for parcel in parcels]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def same(line, right):
    """Whether an answer line says what the right line says: the same order and status, or the same amount."""
    got, want = line.split(), right.split()
    if len(got) != 2 or got[0] != want[0]:
        return False
    if NUMBER.fullmatch(want[1]):
        return NUMBER.fullmatch(got[1].removeprefix("$")) is not None and Decimal(got[1].removeprefix("$")) == Decimal(want[1])
    return got[1] == want[1]


def check_answer(run, expected):
    """Whether the answer's lines are exactly each parcel's total or status, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines for {len(expected)} parcels: {lines!r}"}
    for got, right in zip(lines, expected):
        if not same(got, right):
            return {"correct": False, "reason": f"{got!r} should be {right!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
