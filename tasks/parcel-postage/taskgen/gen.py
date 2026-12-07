"""Writes tasks/parcel-postage from the student's frozen USPS snapshot: python3 gen.py <repo>.

Per case: prices.csv (Notice 123's USPS Ground Advantage-Retail table, as copied into a spreadsheet), zone_chart.csv
(USPS's domestic zone chart for the case's origin prefix, both its tables, as downloaded), orders.csv when the parcels
come in a file, and verifier_00N.py. Each parcel's line must equal the student's checks.expected."""

import csv
import gzip
import json
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/parcel-postage"
OUT = REPO / "tasks/parcel-postage"
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(STUDENT), str(STUDENT / "tests")]
import build_data  # noqa: E402
from verifier.checks import expected  # noqa: E402

CASES = json.loads((HERE / "cases.json").read_text())
HEADER = ["Order", "Ship to ZIP", "Weight (lb)", "Length (in)", "Width (in)", "Height (in)"]


def write_prices(folder):
    _, tiers, by_zone, oversized, _, _ = build_data.prices()
    with open(folder / "prices.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Weight Not Over", *[f"Zone {zone}" for zone in range(1, 10)]])
        for index, (name, _) in enumerate(tiers):
            writer.writerow([name.removesuffix(" lb"), *[by_zone[zone][index] for zone in range(1, 10)]])
        writer.writerow(["Oversized", *[oversized[zone] for zone in range(1, 10)]])


def write_chart(folder, origin):
    response = json.loads(gzip.decompress((STUDENT / "tests/usps/zone-charts.json.gz").read_bytes()))[origin[:3]]
    with open(folder / "zone_chart.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["ZIP Codes", "Zone", "Mail Service"])
        for key in sorted(k for k in response if k.startswith("Column")):
            for entry in response[key]:
                writer.writerow([build_data.HAWAII.get(entry["ZipCodes"], entry["ZipCodes"]), entry["Zone"], entry["MailService"]])
        for entry in response["Zip5Digit"]:
            writer.writerow([entry["ZipCodes"], entry["Zone"], entry["MailService"]])


VERIFIER = '''"""Verifier for parcel-postage case {n}: the final reply's last <answer> block holds one line per parcel, as SKILL.md
states, priced from this case's prices.csv and zone_chart.csv by the student's rules (postage.py)."""

from postage import answer, check_answer

ORIGIN = {origin!r}
# Each parcel as the {source} gives it: order, ship-to ZIP, weight in pounds, then the three sides in inches.
PARCELS = {parcels!r}
EXPECTED = answer("{n}", ORIGIN, PARCELS)


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "postage.py", OUT / "verifiers/postage.py")
sys.path.insert(0, str(OUT / "verifiers"))
import postage  # noqa: E402

for n, spec in CASES.items():
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    write_prices(folder)
    write_chart(folder, spec["origin"])
    files = {"prices.csv": f"use-cases/files/{n}/prices.csv", "zone_chart.csv": f"use-cases/files/{n}/zone_chart.csv"}
    if spec.get("orders_file"):
        with open(folder / "orders.csv", "w", newline="", encoding="utf-8") as handle:
            csv.writer(handle).writerows([HEADER, *spec["parcels"]])
        files["orders.csv"] = f"use-cases/files/{n}/orders.csv"
    source = "orders.csv" if spec.get("orders_file") else "message"
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, origin=spec["origin"], parcels=spec["parcels"], source=source), encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py", "files": files}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = postage.answer(n, spec["origin"], spec["parcels"])
    for line, (order, zip_code, weight, length, width, height) in zip(lines, spec["parcels"]):
        status, fact, zone, tier, price, fees, total = expected(spec["origin"], zip_code, weight, length, width, height)
        want = f"{order} {total}" if status.value == "priced" else f"{order} {status.value}"
        assert line == want, (n, line, want, fact)
        print(n, line, "|", fact)
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
