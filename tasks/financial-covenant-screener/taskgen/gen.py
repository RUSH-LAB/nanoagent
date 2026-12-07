"""Writes financial-covenant-screener's starting files: the lender's spreading-tool export of its borrowers' figures.

    python3 gen.py <repo root>
"""

import csv
import io
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/financial-covenant-screener/use-cases/files"
M, K = "USD millions", "USD thousands"

# (borrower, period, line item, amount, units)
SPREADS = {
    # Max 3.50x, min 3.00x. Harlow sits exactly on 3.50x; Bexley is 3.5004x, which shows as 3.50 but fails.
    "001/covenant_spreads_FY2024.csv": [
        ("Harlow Packaging Inc", "FY2024", "Total Debt", "84.0", M),
        ("Harlow Packaging Inc", "FY2024", "EBITDA", "24.0", M),
        ("Harlow Packaging Inc", "FY2024", "EBIT", "17.6", M),
        ("Harlow Packaging Inc", "FY2024", "Interest Expense", "4.4", M),
        ("Bexley Cold Storage LLC", "FY2024", "Total Debt", "87510", K),
        ("Bexley Cold Storage LLC", "FY2024", "EBITDA", "25000", K),
        ("Bexley Cold Storage LLC", "FY2024", "EBIT", "19200", K),
        ("Bexley Cold Storage LLC", "FY2024", "Interest Expense", "3100", K),
        ("Marrow & Finch Foods", "FY2024", "Total Debt", "41.2", M),
        ("Marrow & Finch Foods", "FY2024", "EBITDA", "15.8", M),
        ("Marrow & Finch Foods", "FY2024", "EBIT", "9.9", M),
        ("Marrow & Finch Foods", "FY2024", "Interest Expense", "3.6", M),
        ("Quarry Lane Logistics", "FY2024", "Total Debt", "12600", K),
        ("Quarry Lane Logistics", "FY2024", "EBITDA", "6300", K),
        ("Quarry Lane Logistics", "FY2024", "EBIT", "4100", K),
        ("Quarry Lane Logistics", "FY2024", "Interest Expense", "900", K),
    ],
    # Max 4.00x, min 2.50x, with last year's spreads in the same export. Tamsin has not sent its FY2024 interest
    # expense (FY2023's is there); Corvid lacks FY2024 debt but its coverage fails.
    "002/covenant_spreads.csv": [
        ("Tamsin Dental Group", "FY2023", "Total Debt", "52.0", M),
        ("Tamsin Dental Group", "FY2023", "EBITDA", "14.0", M),
        ("Tamsin Dental Group", "FY2023", "EBIT", "10.5", M),
        ("Tamsin Dental Group", "FY2023", "Interest Expense", "3.0", M),
        ("Tamsin Dental Group", "FY2024", "Total Debt", "55.0", M),
        ("Tamsin Dental Group", "FY2024", "EBITDA", "15.0", M),
        ("Tamsin Dental Group", "FY2024", "EBIT", "11.2", M),
        ("Corvid Signal Systems", "FY2023", "Total Debt", "30.0", M),
        ("Corvid Signal Systems", "FY2023", "EBITDA", "9.0", M),
        ("Corvid Signal Systems", "FY2023", "EBIT", "7.0", M),
        ("Corvid Signal Systems", "FY2023", "Interest Expense", "2.0", M),
        ("Corvid Signal Systems", "FY2024", "EBITDA", "8.2", M),
        ("Corvid Signal Systems", "FY2024", "EBIT", "4.8", M),
        ("Corvid Signal Systems", "FY2024", "Interest Expense", "2.4", M),
        ("Ostler Farm Supply", "FY2023", "Total Debt", "20.0", M),
        ("Ostler Farm Supply", "FY2023", "EBITDA", "4.0", M),
        ("Ostler Farm Supply", "FY2023", "EBIT", "3.0", M),
        ("Ostler Farm Supply", "FY2023", "Interest Expense", "1.5", M),
        ("Ostler Farm Supply", "FY2024", "Total Debt", "18.0", M),
        ("Ostler Farm Supply", "FY2024", "EBITDA", "5.0", M),
        ("Ostler Farm Supply", "FY2024", "EBIT", "3.9", M),
        ("Ostler Farm Supply", "FY2024", "Interest Expense", "1.2", M),
    ],
    # Max 3.00x, min 4.00x. Vantor's EBITDA is negative; Pellucid earns more interest than it pays; Gristmill's
    # coverage is exactly 4.345x (shows 4.35 half-up); Averill's leverage is 2.345x.
    "004/covenant_spreads_FY2024.csv": [
        ("Vantor Biosciences", "FY2024", "Total Debt", "35.0", M),
        ("Vantor Biosciences", "FY2024", "EBITDA", "-6.4", M),
        ("Vantor Biosciences", "FY2024", "EBIT", "-9.1", M),
        ("Vantor Biosciences", "FY2024", "Interest Expense", "2.8", M),
        ("Pellucid Software Corp", "FY2024", "Total Debt", "10.0", M),
        ("Pellucid Software Corp", "FY2024", "EBITDA", "22.0", M),
        ("Pellucid Software Corp", "FY2024", "EBIT", "18.5", M),
        ("Pellucid Software Corp", "FY2024", "Interest Expense", "-0.3", M),
        ("Gristmill Bakeries", "FY2024", "Total Debt", "21000", K),
        ("Gristmill Bakeries", "FY2024", "EBITDA", "8000", K),
        ("Gristmill Bakeries", "FY2024", "EBIT", "8690", K),
        ("Gristmill Bakeries", "FY2024", "Interest Expense", "2000", K),
        ("Averill Marine Services", "FY2024", "Total Debt", "46900", K),
        ("Averill Marine Services", "FY2024", "EBITDA", "20000", K),
        ("Averill Marine Services", "FY2024", "EBIT", "16400", K),
        ("Averill Marine Services", "FY2024", "Interest Expense", "3200", K),
    ],
    # Max 3.25x, min 3.50x. Balance sheets spread in millions, income statements in thousands for two borrowers.
    "005/covenant_spreads_FY2024.csv": [
        ("Brightwater Clinics", "FY2024", "Total Debt", "61.75", M),
        ("Brightwater Clinics", "FY2024", "EBITDA", "19000", K),
        ("Brightwater Clinics", "FY2024", "EBIT", "13300", K),
        ("Brightwater Clinics", "FY2024", "Interest Expense", "3800", K),
        ("Kestrel Fabrication", "FY2024", "Total Debt", "29.4", M),
        ("Kestrel Fabrication", "FY2024", "EBITDA", "8400", K),
        ("Kestrel Fabrication", "FY2024", "EBIT", "6200", K),
        ("Kestrel Fabrication", "FY2024", "Interest Expense", "1550", K),
        ("Lindqvist Hotels", "FY2024", "Total Debt", "38.0", M),
        ("Lindqvist Hotels", "FY2024", "EBITDA", "12.5", M),
        ("Lindqvist Hotels", "FY2024", "EBIT", "7.0", M),
        ("Lindqvist Hotels", "FY2024", "Interest Expense", "2.1", M),
    ],
}

for name, rows in SPREADS.items():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(["Borrower", "Period", "Line Item", "Amount", "Units"])
    writer.writerows(rows)
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(out.getvalue(), encoding="utf-8")
