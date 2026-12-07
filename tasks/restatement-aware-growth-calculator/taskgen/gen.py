"""Writes each case's filings.csv, the research team's filings tracker export for the companies it covers (originals
and restatements, as each filing reported its revenue), each case's prompt and verifier. Run from the repo root.

Per case: 001 both years restated before the as-of date, one restatement in thousands; 002 one restatement before the
as-of date and one after it; 003 two years in different scales (EUR); 004 a pre-revenue base year; 005 growth exactly
1.245% (half up 1.25, half even 1.24)."""

import csv
import json
from pathlib import Path

TASK = Path.cwd() / "tasks/restatement-aware-growth-calculator"
FIELDS = ["source_id", "company", "fiscal_year", "published_date", "filing_kind", "value", "currency", "unit_scale"]


def row(source_id, company, year, published, kind, value, currency="USD", scale="million"):
    return dict(zip(FIELDS, [source_id, company, year, published, kind, value, currency, scale]))


CASES = {
    "001": ("Northstar Analytics", "2025-07-01", "both restatements published before the as-of date", [
        row("NSTA-10K-FY22", "Northstar Analytics", "FY2022", "2023-02-16", "original", "86.40"),
        row("NSTA-10K-FY23", "Northstar Analytics", "FY2023", "2024-02-15", "original", "100.00"),
        row("NSTA-10KA-FY23", "Northstar Analytics", "FY2023", "2025-04-01", "amended", "110000", scale="thousand"),
        row("NSTA-10K-FY24", "Northstar Analytics", "FY2024", "2025-02-20", "original", "132.00"),
        row("NSTA-10KA-FY24", "Northstar Analytics", "FY2024", "2025-06-15", "amended", "121.00"),
        row("CLDR-10K-FY23", "Calder Robotics", "FY2023", "2024-03-12", "original", "244.7"),
        row("CLDR-10K-FY24", "Calder Robotics", "FY2024", "2025-03-11", "original", "268.1"),
        row("BWTR-10K-FY23", "Brightwater Utilities", "FY2023", "2024-02-28", "original", "1312.5"),
        row("BWTR-10K-FY24", "Brightwater Utilities", "FY2024", "2025-02-26", "original", "1388.9"),
        row("BWTR-10KA-FY24", "Brightwater Utilities", "FY2024", "2025-08-12", "amended", "1371.4"),
    ], "What was Northstar Analytics' revenue growth from FY2023 to FY2024, as of July 1, 2025? Our filings tracker"
       " export is attached."),
    "002": ("Pellham Logistics", "2025-03-01", "a cutoff after one restatement and before the other", [
        row("PLLM-10K-FY23", "Pellham Logistics", "FY2023", "2024-03-07", "original", "412.6"),
        row("PLLM-10KA-FY23", "Pellham Logistics", "FY2023", "2024-11-14", "amended", "405.9"),
        row("PLLM-10K-FY24", "Pellham Logistics", "FY2024", "2025-02-27", "original", "438.2"),
        row("PLLM-10KA-FY24", "Pellham Logistics", "FY2024", "2025-05-09", "amended", "431.0"),
        row("ORSN-10K-FY23", "Orson Medical Devices", "FY2023", "2024-02-22", "original", "96.35"),
        row("ORSN-10K-FY24", "Orson Medical Devices", "FY2024", "2025-02-20", "original", "104.80"),
        row("TRVL-10K-FY23", "Travalia Hotels", "FY2023", "2024-03-01", "original", "731.0"),
        row("TRVL-10K-FY24", "Travalia Hotels", "FY2024", "2025-04-02", "original", "802.4"),
    ], "For our backtest I need Pellham Logistics' FY2023 to FY2024 revenue growth as it would have looked on March 1,"
       " 2025, using only what had been published by that date. The filings are attached."),
    "003": ("Harbor Textiles", "2025-07-01", "the two years in different scales", [
        row("HRBT-AR-FY22", "Harbor Textiles", "FY2022", "2023-03-02", "original", "188", "EUR"),
        row("HRBT-AR-FY23", "Harbor Textiles", "FY2023", "2024-03-01", "original", "200", "EUR"),
        row("HRBT-AR-FY24", "Harbor Textiles", "FY2024", "2025-03-01", "original", "150000", "EUR", "thousand"),
        row("VLDM-AR-FY23", "Veldmann Chemie", "FY2023", "2024-03-14", "original", "2140", "EUR"),
        row("VLDM-AR-FY24", "Veldmann Chemie", "FY2024", "2025-03-13", "original", "2077", "EUR"),
        row("ASHG-AR-FY23", "Ashgrove Retail", "FY2023", "2024-04-18", "original", "512.3", "GBP"),
        row("ASHG-AR-FY24", "Ashgrove Retail", "FY2024", "2025-04-17", "original", "540.9", "GBP"),
    ], "Can you work out Harbor Textiles' revenue growth FY2023 to FY2024 as of July 1, 2025? Filings attached."),
    "004": ("Lumen Transit", "2025-07-01", "a base year with no revenue", [
        row("LMNT-10K-FY23", "Lumen Transit", "FY2023", "2024-01-31", "original", "0"),
        row("LMNT-10K-FY24", "Lumen Transit", "FY2024", "2025-01-31", "original", "18.4"),
        row("GRDX-10K-FY23", "Gridex Energy", "FY2023", "2024-02-29", "original", "57.2"),
        row("GRDX-10K-FY24", "Gridex Energy", "FY2024", "2025-02-27", "original", "71.9"),
        row("GRDX-10KA-FY24", "Gridex Energy", "FY2024", "2025-06-03", "amended", "70.6"),
    ], "Lumen Transit revenue growth, FY2023 to FY2024, as of 1 July 2025, from the attached filings please."),
    "005": ("Cobalt Foods", "2025-07-01", "growth of exactly 1.245%", [
        row("CBLT-10K-FY22", "Cobalt Foods", "FY2022", "2023-03-22", "original", "78415", scale="thousand"),
        row("CBLT-10K-FY23", "Cobalt Foods", "FY2023", "2024-03-20", "original", "80000", scale="thousand"),
        row("CBLT-10K-FY24", "Cobalt Foods", "FY2024", "2025-03-18", "original", "80996", scale="thousand"),
        row("MRWN-10K-FY23", "Marlow Nutrition", "FY2023", "2024-03-06", "original", "33120", scale="thousand"),
        row("MRWN-10K-FY24", "Marlow Nutrition", "FY2024", "2025-03-05", "original", "35874", scale="thousand"),
        row("MRWN-10KA-FY24", "Marlow Nutrition", "FY2024", "2025-05-21", "amended", "35402", scale="thousand"),
    ], "Quick one: Cobalt Foods' FY2023 to FY2024 revenue growth as of July 1, 2025, to two decimals. Filings attached."),
}
VERIFIER = '''"""Use case {case} of restatement-aware-growth-calculator: {about}."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("{case}", "{company}", "FY2023", "FY2024", "{as_of}")


def check(run):
    return check_answer(run, EXPECTED)
'''
for case, (company, as_of, about, rows, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "filings.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py",
            "files": {"filings.csv": f"use-cases/files/{case}/filings.csv"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n")
    (TASK / f"verifiers/verifier_{case}.py").write_text(VERIFIER.format(case=case, about=about, company=company, as_of=as_of))
    print(case, company, len(rows), "filings")
