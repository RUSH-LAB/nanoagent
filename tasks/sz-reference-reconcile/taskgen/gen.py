"""Writes sz-reference-reconcile's five cases: a bank statement export and a ledger export per month, the bookkeeper's
request in words, verifiers on the student's operation.expected, and checks every plausible mistake changes some
case: python3 gen.py <repo>

Each case reconciles the month before the run's: its dates and the memos that name a day or month are written as
placeholders the run renders. Rendered for a run on the 1st of the month after the case's month below, a case's files
are exactly its rows here. No reference names a date (the answer lists the references, and a short date form such as
0331 can't be told from an amount's digits), and the IDs are plain numbers."""

import calendar
import csv
import io
import json
import re
import shutil
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/sz-reference-reconcile"
sys.path[:0] = [str(TASK / "verifiers"), str(REPO / "benchmark")]
import recon  # noqa: E402
import rundate  # noqa: E402

# case: (prompt, month, bank rows (day, description, reference, amount), ledger rows (day, account, reference, memo, amount))
CASES = {
    "001": ("Month end for March. Can you reconcile the bank statement against our ledger by payment reference? Both "
            "exports are attached. I need to see where they don't agree and the total gap.", "2027-03",
            [(2, "FASTER PAYMENT HOLLIS LTD", "INV-2041", "1250.00"), (8, "FASTER PAYMENT KADE & CO", "INV-2042", "600.00"),
             (11, "DIRECT DEBIT NORTHWIND SUPPLY", "PAY-4310", "-480.00"), (19, "FASTER PAYMENT KADE & CO", "INV-2042", "600.00"),
             (24, "FASTER PAYMENT BRAMBLE CAFE", "INV-2045", "320.00"), (31, "MONTHLY ACCOUNT FEE", "FEE-4331", "-15.00")],
            [(2, "Accounts receivable", "INV-2041", "Hollis Ltd", "1250.00"), (8, "Accounts receivable", "INV-2042", "Kade & Co", "1200.00"),
             (11, "Accounts payable", "PAY-4310", "Northwind Supply", "-480.00"), (24, "Accounts receivable", "INV-2045", "Bramble Cafe", "350.00"),
             (29, "Accounts payable", "CHQ-1187", "Cheque to Pellow Print", "-275.00")]),
    "002": ("Could you reconcile April for me? Bank statement and the cash account from the ledger are attached. Match "
            "them up by reference and tell me what's off.", "2027-04",
            [(1, "DIRECT DEBIT CLEARLINE TELECOM", "DD-5501", "-89.99"), (3, "FASTER PAYMENT ORRIN GROUP", "INV-3310", "2400.00"),
             (6, "RETURNED DIRECT DEBIT CLEARLINE", "DD-5501", "89.99"), (14, "FASTER PAYMENT MOSS & DALE", "INV-3311", "1000.00"),
             (30, "CREDIT INTEREST", "INT-4430", "3.12")],
            [(1, "Telephone", "DD-5501", "Clearline April", "-89.99"), (3, "Accounts receivable", "INV-3310", "Orrin Group", "2400.00"),
             (9, "Accounts receivable", "REF-0077", "Refund to Tarn Ltd", "-500.00"), (12, "Accounts receivable", "REF-0077", "Refund reversed, posted twice", "500.00"),
             (14, "Accounts receivable", "INV-3311", "Moss & Dale", "1100.00")]),
    "003": ("hey, can you do the bank rec for may? statement and ledger exports attached. go by the reference on each line",
            "2027-05",
            [(4, "CARD SETTLEMENT", "SET-4504", "812.40"), (5, "FASTER PAYMENT LINDQVIST AB", "INV-4102", "300.00"),
             (5, "FASTER PAYMENT LINDQVIST AB", "INV-4102", "450.00"), (12, "REFUND TO CUSTOMER", "RFD-0112", "-64.50"),
             (18, "DIRECT DEBIT HMRC VAT", "VAT-4518", "-2210.00"), (27, "CARD SETTLEMENT", "SET-4527", "640.00")],
            [(4, "Sales", "SET-4504", "Card takings 1-3 May", "812.40"), (5, "Accounts receivable", "INV-4102", "Lindqvist deposit", "250.00"),
             (5, "Accounts receivable", "INV-4102", "Lindqvist balance", "500.00"), (12, "Sales returns", "RFD-0112", "Refund order 8841", "-64.50"),
             (18, "VAT control", "VAT-4518", "VAT quarter to March", "-2210.00"), (27, "Sales", "SET-4527", "Card takings 24-26 May", "604.00")]),
    "004": ("The June bank statement and ledger balance to the penny overall, but I want to be sure every payment "
            "matches. Can you reconcile them by reference? Exports attached.", "2027-06",
            [(2, "FASTER PAYMENT ASHGROVE", "INV-5120", "1500.00"), (9, "DIRECT DEBIT PARCELWAY", "PAY-4609", "-145.00"),
             (15, "FASTER PAYMENT QUILL STUDIO", "INV-5124", "780.00"), (22, "STANDING ORDER RENT", "RNT-4622", "-1800.00")],
            [(2, "Accounts receivable", "INV-5120", "Ashgrove", "1500.00"), (9, "Postage", "PAY-4609", "Parcelway June", "-95.00"),
             (15, "Accounts receivable", "INV-5124", "Quill Studio", "730.00"), (22, "Rent", "RNT-4622", "June rent", "-1800.00")]),
    "005": ("Can you reconcile July? I've attached the bank statement and the ledger export. For each reference I'd like "
            "both sides and the difference, and then the total that's out.", "2027-07",
            [(1, "FASTER PAYMENT WREN HOUSE", "INV-6001", "950.00"), (6, "DIRECT DEBIT SPARKS ENERGY", "DD-4706", "-212.35"),
             (13, "CHEQUE PAID IN", "CHQ-2290", "400.00"), (20, "FASTER PAYMENT WREN HOUSE", "INV-6003", "1220.00"),
             (26, "UNPAID CHEQUE RETURNED", "CHQ-2290", "-400.00"), (31, "MONTHLY ACCOUNT FEE", "FEE-4731", "-15.00")],
            [(1, "Accounts receivable", "INV-6001", "Wren House", "950.00"), (6, "Electricity", "DD-4706", "Sparks July", "212.35"),
             (13, "Accounts receivable", "CHQ-2290", "Cheque from Fell & Sons", "400.00"), (20, "Accounts receivable", "INV-6003", "Wren House", "1220.00"),
             (28, "Accounts payable", "PAY-4728", "Halden Tools", "-640.00")]),
}

VERIFIER = '''"""Use case {n} of sz-reference-reconcile: the month before the run's (written for {month})."""

from recon import check_reconciliation, reconcile_lines
from rundate import today

EXPECTED = reconcile_lines("{n}", today)


def check(run):
    return check_reconciliation(run, EXPECTED)
'''


MONTHS = list(calendar.month_name)[1:]


def day_steps(month, day):
    """Day ``day`` of the case's month, the month before the run's: counted from its 1st up to the 28th, its last day
    the day before the run's month starts, and a 29th or 30th that is not the last counted back from there."""
    length = calendar.monthrange(int(month[:4]), int(month[5:]))[1]
    return f"-1m+{day - 1}d" if day <= 28 else f"+0m-{length - day + 1}d"


def relative(month, text):
    """``text`` with the case's month made relative: a day range before a month name (\"1-3 May\"), and any month name
    (counted back from the case's month)."""
    number = int(month[5:])
    text = re.sub(rf"\b(\d+)-(\d+) {MONTHS[number - 1]}\b", lambda m: f"{{{{{day_steps(month, int(m.group(1)))}|%-d}}}}-"
                  f"{{{{{day_steps(month, int(m.group(2)))}|%-d}}}} {MONTHS[number - 1]}", text)
    return re.sub(rf"\b(?:{'|'.join(MONTHS)})\b", lambda m: f"{{{{-{number - MONTHS.index(m.group().capitalize())}m|%B}}}}", text,
                  flags=re.I)


def misread(bank, ledger, *, flipped=False, drop_one_sided=False, presence_by_amount=False, first_entry_only=False,
            net_total=False, matched_omitted=False):
    def sums(rows):
        out = {}
        for row in rows:
            if first_entry_only and row[2] in out:
                continue
            out[row[2]] = out.get(row[2], 0) + int(Decimal(row[-1]) * 100)
        return out
    b, lsum = sums(bank), sums(ledger)
    if presence_by_amount:
        b, lsum = {k: v for k, v in b.items() if v}, {k: v for k, v in lsum.items() if v}
    refs = sorted(set(b) | set(lsum)) if not drop_one_sided else sorted(set(b) & set(lsum))
    lines, diffs = [], []
    for ref in refs:
        diff = (lsum.get(ref, 0) - b.get(ref, 0)) if flipped else (b.get(ref, 0) - lsum.get(ref, 0))
        diffs.append(diff)
        if not (matched_omitted and diff == 0):
            lines.append(" ".join([ref, recon.money(b[ref]) if ref in b else "none",
                                   recon.money(lsum[ref]) if ref in lsum else "none", recon.money(diff)]))
    return lines + [f"Total: {recon.money(abs(sum(diffs)) if net_total else sum(map(abs, diffs)))}"]


MISTAKES = {"difference taken ledger minus bank": {"flipped": True},
            "references on one side only left out": {"drop_one_sided": True},
            "a side netting to zero shown as none": {"presence_by_amount": True},
            "only the first entry per reference": {"first_entry_only": True},
            "total taken as the net gap": {"net_total": True},
            "matched references left out": {"matched_omitted": True}}
for folder in (TASK / "use-cases/files").glob("*"):
    shutil.rmtree(folder)
def table(header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


for n, (prompt, month, bank, ledger) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True)
    anchor = date(int(month[:4]) + int(month[5:]) // 12, int(month[5:]) % 12 + 1, 1)
    bank_header = ["Date", "Transaction ID", "Description", "Reference", "Amount"]
    ledger_header = ["Date", "Entry No", "Account", "Reference", "Memo", "Amount"]
    files = {
        "bank_statement.csv": (
            table(bank_header, ([f"{month}-{day:02d}", f"TXN{40000 + int(n) * 100 + i}", desc, ref, amount]
                                for i, (day, desc, ref, amount) in enumerate(bank, 1))),
            table(bank_header, ([f"{{{{{day_steps(month, day)}}}}}", f"TXN{40000 + int(n) * 100 + i}", desc, relative(month, ref),
                                 amount] for i, (day, desc, ref, amount) in enumerate(bank, 1)))),
        "ledger.csv": (
            table(ledger_header, ([f"{month}-{day:02d}", f"JE-{4000 + int(n) * 100 + i}", account, ref, memo, amount]
                                  for i, (day, account, ref, memo, amount) in enumerate(ledger, 1))),
            table(ledger_header, ([f"{{{{{day_steps(month, day)}}}}}", f"JE-{4000 + int(n) * 100 + i}", account,
                                   relative(month, ref), relative(month, memo), amount]
                                  for i, (day, account, ref, memo, amount) in enumerate(ledger, 1)))),
    }
    for name, (plain, placeholders) in files.items():
        assert rundate.render(placeholders, anchor) == plain, (n, name)
        (folder / name).write_text(placeholders, encoding="utf-8")
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, month=month), encoding="utf-8")
    text = relative(month, prompt)
    assert rundate.render(text, anchor).lower() == prompt.lower(), (n, text)
    use = {"prompt": text, "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
           "files": {name: f"use-cases/files/{n}/{name}" for name in ("bank_statement.csv", "ledger.csv")}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    expected = recon.reconcile_lines(n, anchor)
    assert expected == misread(bank, ledger), (n, expected, misread(bank, ledger))
    print(n, expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n, (_, _, bank, ledger) in CASES.items() if misread(bank, ledger, **kw) != misread(bank, ledger)]
    print(f"{mistake:40} {' '.join(changed) or 'NONE'}")
    bad |= not changed
shutil.rmtree(TASK / "verifiers/__pycache__", ignore_errors=True)
sys.exit(1 if bad else 0)
