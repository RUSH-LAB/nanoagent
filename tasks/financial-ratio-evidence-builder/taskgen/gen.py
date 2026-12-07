"""Write financial-ratio-evidence-builder's statement exports, verifiers and use cases, and check that every plausible
mistake changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import io
import json
import sys
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

TASK = Path.cwd() / "tasks/financial-ratio-evidence-builder"
sys.path.insert(0, str(TASK / "verifiers"))
import statements  # noqa: E402


def statement(title, unit, header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow([title])
    writer.writerow([unit])
    writer.writerow(["", *header])
    for label, *values in rows:
        writer.writerow([label, *values])
    return out.getvalue()


def export(company, *parts):
    return f"{company}\n" + "\n".join(statement(*part) for part in parts)


Y2 = ["December 31 2024", "December 31 2023"]
CASES = {
    "001": ("harbor-lane-foods-financials.csv", "Harbor Lane Foods Inc.", [("return_on_assets_percent", "2024")],
            "Can you work out Harbor Lane Foods' return on assets for 2024? I downloaded their statements from the investor relations page, they're in the attached CSV.",
            export("Harbor Lane Foods Inc.",
                   ("Consolidated Statements of Operations", "(In thousands of U.S. dollars)", ["Year ended December 31 2024", "Year ended December 31 2023"], [
                       ("Net sales", "2,418,930", "2,301,442"), ("Cost of sales", "(1,932,115)", "(1,808,760)"),
                       ("Gross profit", "486,815", "492,682"), ("Selling, general and administrative", "(498,207)", "(461,330)"),
                       ("Operating income (loss)", "(11,392)", "31,352"), ("Interest expense", "(31,740)", "(14,980)"),
                       ("Income (loss) before income taxes", "(43,132)", "16,372"), ("Income tax benefit (expense)", "5,650", "(3,457)"),
                       ("Net income (loss)", "(37,482)", "12,915")]),
                   ("Consolidated Balance Sheets", "(In millions of U.S. dollars)", Y2, [
                       ("Cash and cash equivalents", "48.2", "61.5"), ("Accounts receivable, net", "156.9", "149.3"),
                       ("Inventories", "211.4", "198.7"), ("Prepaid expenses and other", "18.6", "15.2"),
                       ("Total current assets", "435.1", "424.7"), ("Property and equipment, net", "612.8", "574.0"),
                       ("Goodwill", "186.0", "156.0"), ("Other assets", "50.7", "42.6"), ("Total assets", "1,284.6", "1,197.3"),
                       ("Accounts payable", "172.3", "160.9"), ("Accrued liabilities", "88.5", "79.4"),
                       ("Current portion of long-term debt", "25.0", "20.0"), ("Total current liabilities", "285.8", "260.3"),
                       ("Long-term debt", "512.0", "401.0"), ("Other liabilities", "47.1", "44.6"), ("Total liabilities", "844.9", "705.9"),
                       ("Total shareholders' equity", "439.7", "491.4"), ("Total liabilities and shareholders' equity", "1,284.6", "1,197.3")]))),
    "002": ("kestrel-balance-sheet.csv", "Kestrel Outdoor Co.", [("current_ratio", "2024")],
            "What's Kestrel Outdoor's current ratio at the end of 2024? Our loan agreement with them has a covenant on it, so I'd like the exact figure. Their balance sheet is attached.",
            export("Kestrel Outdoor Co.",
                   ("Consolidated Balance Sheets", "(In thousands of U.S. dollars)", Y2, [
                       ("Cash and cash equivalents", "41,250", "52,110"), ("Accounts receivable", "88,930", "79,450"),
                       ("Inventories", "214,600", "151,380"), ("Prepaid expenses", "17,920", "15,100"),
                       ("Total current assets", "362,700", "298,040"), ("Property and equipment, net", "185,300", "170,900"),
                       ("Intangible assets", "22,000", "24,500"), ("Total assets", "570,000", "493,440"),
                       ("Accounts payable", "141,800", "128,400"), ("Accrued expenses", "63,100", "58,600"),
                       ("Short-term borrowings", "105,000", "112,000"), ("Current lease liabilities", "12,500", "11,500"),
                       ("Total current liabilities", "322,400", "310,500"), ("Long-term lease liabilities", "48,200", "52,600"),
                       ("Long-term debt", "60,000", "40,000"), ("Total liabilities", "430,600", "403,100"),
                       ("Total stockholders' equity", "139,400", "90,340"), ("Total liabilities and stockholders' equity", "570,000", "493,440")]))),
    "003": ("norrland-timber-2024.csv", "Norrland Timber AB", [("return_on_assets_percent", "2024"), ("current_ratio", "2024")],
            "Norrland Timber's annual report numbers are in the attached file. For my peer comparison I need their return on assets and current ratio for 2024.",
            export("Norrland Timber AB",
                   ("Consolidated income statement", "(Amounts in SEK millions)", ["2024", "2023"], [
                       ("Net sales", "3,912.4", "3,688.0"), ("Operating expenses", "(3,598.1)", "(3,402.6)"),
                       ("Operating profit", "314.3", "285.4"), ("Net financial items", "(42.0)", "(37.9)"),
                       ("Profit before tax", "272.3", "247.5"), ("Income tax", "(57.7)", "(51.8)"), ("Net income", "214.6", "195.7"),
                       ("Net income attributable to owners of the parent", "201.3", "184.2"),
                       ("Net income attributable to non-controlling interests", "13.3", "11.5")]),
                   ("Consolidated balance sheet", "(Amounts in SEK thousands)", ["31 Dec 2024", "31 Dec 2023"], [
                       ("Forest assets", "2,104,500", "2,012,800"), ("Property, plant and equipment", "603,050", "590,700"),
                       ("Total non-current assets", "2,707,550", "2,603,500"), ("Inventories", "1,052,300", "1,001,600"),
                       ("Trade receivables", "618,450", "577,900"), ("Cash and cash equivalents", "134,000", "104,900"),
                       ("Total current assets", "1,804,750", "1,684,400"), ("Total assets", "4,512,300", "4,287,900"),
                       ("Total equity", "2,410,900", "2,268,100"), ("Borrowings", "802,600", "851,000"),
                       ("Deferred tax liabilities", "95,400", "91,000"), ("Total non-current liabilities", "898,000", "942,000"),
                       ("Trade payables", "712,300", "640,500"), ("Current borrowings", "380,000", "330,000"),
                       ("Other current liabilities", "111,100", "107,300"), ("Total current liabilities", "1,203,400", "1,077,800"),
                       ("Total equity and liabilities", "4,512,300", "4,287,900")]))),
    "004": ("pinecrest-10k-statements.csv", "Pinecrest Software Inc.", [("return_on_assets_percent", "2023"), ("return_on_assets_percent", "2024")],
            "Could you give me Pinecrest Software's return on assets for 2023 and for 2024? I copied the statements out of their 10-K into a CSV.",
            export("Pinecrest Software Inc.",
                   ("Consolidated Statements of Operations", "(In thousands of U.S. dollars)", ["Year ended December 31 2024", "Year ended December 31 2023", "Year ended December 31 2022"], [
                       ("Revenue", "512,800", "431,600", "362,900"), ("Cost of revenue", "(118,000)", "(103,600)", "(90,700)"),
                       ("Gross profit", "394,800", "328,000", "272,200"), ("Research and development", "(142,300)", "(121,900)", "(103,400)"),
                       ("Sales and marketing", "(151,200)", "(130,800)", "(112,600)"), ("General and administrative", "(36,400)", "(31,100)", "(24,900)"),
                       ("Operating income", "64,900", "44,200", "31,300"), ("Other income, net", "9,600", "7,800", "5,600"),
                       ("Income before income taxes", "74,500", "52,000", "36,900"), ("Provision for income taxes", "(15,600)", "(10,800)", "(6,400)"),
                       ("Net income", "58,900", "41,200", "30,500")]),
                   ("Consolidated Balance Sheets", "(In thousands of U.S. dollars)", Y2, [
                       ("Cash and cash equivalents", "214,300", "168,900"), ("Short-term investments", "120,000", "85,000"),
                       ("Accounts receivable, net", "96,400", "78,200"), ("Prepaid expenses and other current assets", "21,700", "17,900"),
                       ("Total current assets", "452,400", "350,000"), ("Property and equipment, net", "61,800", "52,600"),
                       ("Operating lease right-of-use assets", "38,200", "42,400"), ("Goodwill", "210,000", "170,000"),
                       ("Intangible assets, net", "50,000", "40,000"), ("Total assets", "812,400", "655,000"),
                       ("Accounts payable", "18,300", "15,700"), ("Accrued expenses", "64,500", "55,200"),
                       ("Deferred revenue", "171,200", "140,100"), ("Total current liabilities", "254,000", "211,000"),
                       ("Deferred revenue, noncurrent", "22,600", "19,800"), ("Operating lease liabilities", "36,400", "41,200"),
                       ("Total liabilities", "313,000", "272,000"), ("Total stockholders' equity", "499,400", "383,000"),
                       ("Total liabilities and stockholders' equity", "812,400", "655,000")]))),
    "005": ("alpenrand-statements.csv", "Alpenrand Medical GmbH", [("current_ratio", "2024"), ("current_ratio", "2023")],
            "Alpenrand Medical's fiscal year ends in June. What was their current ratio for fiscal 2024, and for fiscal 2023? The statements are in alpenrand-statements.csv.",
            export("Alpenrand Medical GmbH",
                   ("Income statement", "(In thousands of euros)", ["Year ended 30 June 2024", "Year ended 30 June 2023"], [
                       ("Revenue", "162,400", "158,900"), ("Operating costs", "(160,100)", "(152,800)"),
                       ("Operating profit", "2,300", "6,100"), ("Finance costs", "(3,600)", "(2,900)"),
                       ("Profit (loss) before tax", "(1,300)", "3,200"), ("Income tax", "300", "(900)"), ("Net income (loss)", "(1,000)", "2,300")]),
                   ("Balance sheet", "(In thousands of euros)", ["30 June 2024", "30 June 2023"], [
                       ("Cash and cash equivalents", "22,140", "31,080"), ("Trade receivables", "41,960", "38,420"),
                       ("Inventories", "35,700", "29,900"), ("Other current assets", "4,200", "3,600"),
                       ("Total current assets", "104,000", "103,000"), ("Property, plant and equipment", "58,300", "55,100"),
                       ("Intangible assets", "17,700", "19,900"), ("Total assets", "180,000", "178,000"),
                       ("Trade payables", "27,500", "24,100"), ("Current borrowings", "41,000", "18,000"),
                       ("Provisions", "9,500", "8,700"), ("Other current liabilities", "3,000", "2,400"),
                       ("Total current liabilities", "81,000", "53,200"), ("Non-current borrowings", "20,000", "45,000"),
                       ("Pension obligations", "6,000", "5,800"), ("Total liabilities", "107,000", "104,000"),
                       ("Total equity", "73,000", "74,000"), ("Total equity and liabilities", "180,000", "178,000")]))),
}


def table(text):
    """{label: {year: Decimal in currency units}}, read independently of statements.py."""
    found, factor, years = {}, None, None
    for row in csv.reader(text.splitlines()):
        if not row or not row[0] and len(row) == 1:
            continue
        if row[0].startswith("("):
            factor = Decimal(1000) if "thousand" in row[0] else Decimal(1000000)
        elif not row[0] and len(row) > 1:
            years = [cell[-4:] for cell in row[1:]]
        elif len(row) > 1:
            found[row[0]] = {y: (Decimal(c.replace(",", "").strip("()")) * (-1 if c.startswith("(") else 1), factor)
                             for y, c in zip(years, row[1:])}
    return found


def simulate(text, asked, mistake=None):
    rows = table(text)

    def get(label, year):
        value, factor = rows[label].get(year, (None, None))
        if value is None:
            return None
        if mistake == "scale-ignored":
            factor = 1
        if mistake == "brackets-positive":
            value = abs(value)
        return value * factor

    rounding = {"half-even": ROUND_HALF_EVEN, "truncate": ROUND_DOWN}.get(mistake, ROUND_HALF_UP)
    lines = []
    for ratio, year in asked:
        prior = str(int(year) - 1)
        if ratio == "current_ratio":
            label = f"Current ratio FY{year}"
            liabilities = "Total liabilities" if mistake == "total-liabilities" and "Total liabilities" in rows else "Total current liabilities"
            raw = get("Total current assets", year) / get(liabilities, year)
            lines.append(f"{label}: {raw.quantize(Decimal('0.01'), rounding=rounding)}")
            continue
        label = f"Return on assets FY{year}"
        income = "Net income attributable to owners of the parent" if mistake == "attributable" and "Net income attributable to owners of the parent" in rows else \
            "Net income" if "Net income" in rows else "Net income (loss)"
        end, start = get("Total assets", year), get("Total assets", prior)
        if mistake == "year-end-only":
            average = end
        elif start is None:
            lines.append(f"{label}: missing data")
            continue
        else:
            average = (start + end) / 2
        raw = get(income, year) / average * 100
        lines.append(f"{label}: {raw.quantize(Decimal('0.01'), rounding=rounding)}%")
    return lines


MISTAKES = ["scale-ignored", "brackets-positive", "half-even", "truncate", "total-liabilities", "attributable", "year-end-only"]
VERIFIER = '''"""Use case {n} of financial-ratio-evidence-builder: {company}'s ratios from {name}."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = {asked!r}
EXPECTED = lines("{n}", {name!r}, {company!r}, ASKED)


def check(run):
    return check_lines(run, EXPECTED)
'''
for n, (name, company, asked, prompt, text) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")
    want = statements.lines(n, name, company, asked)
    assert simulate(text, asked) == want, (n, simulate(text, asked), want)
    print(n, " | ".join(want))
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, company=company, name=name, asked=asked), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {name: f"use-cases/files/{n}/{name}"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
for mistake in MISTAKES:
    hits = [n for n, (_, _, asked, _, text) in CASES.items() if simulate(text, asked, mistake) != simulate(text, asked)]
    print(f"{mistake:18} caught by {', '.join(hits) or 'NONE'}")
    assert hits, mistake
