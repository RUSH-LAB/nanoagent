"""Development only: cut the bundled City Pair snapshot (data/city_pairs.json) out of GSA's FY27 awards CSV.

It keeps the CSV's 24 columns verbatim (names and string values) for the rows the scenarios need plus
distractor rows, and records where they came from. The CSV itself is not bundled (17,403 rows, 2.9 MB).

    uv run python -m plugin.tools_dev.snapshot <awards_2027.csv> [<out.json>]

The tests check the committed snapshot's invariants; they cannot re-read the CSV, which stays outside the repo.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

SOURCE = {
    "url": "https://www.gsa.gov/system/files/awards_2027.csv",
    "program": "GSA City Pair Program, fiscal year 2027 awards (10/01/2026-09/30/2027)",
    "last_modified": "2026-11-01T11:00:00Z",
    "downloaded": "2026-11-02",
    "note": "GSA rebuilds this file daily; the sha256 is that of the downloaded snapshot.",
}
# Each bundled row, by (ORIGIN_AIRPORT_ABBREV, DESTINATION_AIRPORT_ABBREV) as the CSV spells it: every
# award row of that pair is kept (ATL-CTA has two, one per carrier and effective window).
PAIRS = {
    # scenario rows
    ("DCA", "ORD"): "chicago-review; tokyo-negotiation, tokyo-fisheries-talks, tokyo-standards-session (a domestic leg's pair, a distractor there)",
    ("ATL", "DCA"): "atlanta-site-visit, atlanta-hill-briefing",
    ("BOS", "DCA"): "boston-modernization-lead, boston-records-conference, boston-climate-meeting",
    ("DCA", "DEN"): "boulder-instrument-review, boulder-calibration-check, boulder-sensor-audit",
    ("DEN", "LAX"): "denver-water-workshop, denver-survey-meeting, denver-basin-briefing, denver-forecast-exchange, denver-aquifer-panel",
    ("LON", "WAS"): "london-briefing, london-standards-meeting",
    ("FRA", "WAS"): "frankfurt-consultation",
    ("TYO", "WAS"): "tokyo-negotiation, tokyo-fisheries-talks, tokyo-standards-session",
    ("ATL", "CTA"): "catania-port-visit",
    ("DCA", "HNL"): "honolulu-reef-survey (OCONUS, but domestic: airport codes, not WAS-HNL)",
    # distractors
    ("ATL", "BWI"): "cheaper _CA into BWI than into DCA",
    ("ATL", "IAD"): "same fares as ATL-DCA, other airport",
    ("BOS", "BWI"): "_CA $2 below BOS-DCA",
    ("BOS", "IAD"): "other DC airport",
    ("BWI", "DEN"): "cheaper _CA from BWI than from DCA",
    ("DEN", "IAD"): "other DC airport",
    ("BWI", "ORD"): "YCA $4 below DCA-ORD",
    ("IAD", "ORD"): "other DC airport",
    ("BWI", "HNL"): "cheaper _CA to Honolulu from BWI than from DCA",
    ("HNL", "IAD"): "other DC airport",
    ("DCA", "LAX"): "honolulu-reef-survey's domestic connecting leg, a distractor",
    ("DCA", "DFW"): "unused domestic pair",
    ("ATL", "DFW"): "unused domestic pair",
    ("ABJ", "WAS"): "unused international pair with _CP and BUSINESS fares",
    ("ORD", "DJT"): "a real row that breaks GSA's alphabetical-order rule (DJT sorts before ORD)",
}


def build(csv_path):
    raw = Path(csv_path).read_bytes()
    with Path(csv_path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames)
        rows = list(reader)
    kept = [row for row in rows if (row["ORIGIN_AIRPORT_ABBREV"], row["DESTINATION_AIRPORT_ABBREV"]) in PAIRS]
    found = {(row["ORIGIN_AIRPORT_ABBREV"], row["DESTINATION_AIRPORT_ABBREV"]) for row in kept}
    missing = sorted(set(PAIRS) - found)
    if missing:
        raise SystemExit(f"pairs not in the CSV: {missing}")
    kept.sort(key=lambda row: (int(row["ITEM_NUM"]), row["EFFECTIVE_DATE"][6:] + row["EFFECTIVE_DATE"][:5]))
    return {
        "source": {**SOURCE, "sha256": hashlib.sha256(raw).hexdigest(), "rows_in_source": len(rows)},
        "why": {f"{origin}-{destination}": why for (origin, destination), why in PAIRS.items()},
        "columns": columns,
        "rows": kept,
    }


def main():
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / "data" / "city_pairs.json"
    out.write_text(json.dumps(build(sys.argv[1]), indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
