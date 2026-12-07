"""Writes invoice-reconciliation's five cases: each attaches invoices.csv and payments.csv, a small business's
accounting exports, and checks that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder>
"""
import csv
import json
import random
import shutil
import sys
from pathlib import Path

TASK = Path(sys.argv[1])
sys.path[:0] = [str(TASK / "verifiers")]
from ledger import answer  # noqa: E402

CUSTOMERS = {
    "001": ["Bright Path Dental", "Cole & Ames LLP", "Harbor Yoga", "Mesa Verde Realty", "Northside Bakery", "Pine Street Vet"],
    "002": ["Alder Fitness", "Copperline Cafe", "Dunmore Auto", "Greenleaf Florist", "Kestrel Books", "Lakeview Pediatrics", "Riverbend Inn"],
    "003": ["Ashford Schools", "Bayside Marina", "Crestwood HOA", "Fairmont Clinic", "Granite Labs", "Juniper Hotel", "Oak & Iron Gym", "Summit Church"],
    "004": ["Acme Plumbing", "Birchwood Deli", "Castle Hardware", "Delta Print", "Evergreen Spa", "Foxglove Studio"],
    "005": ["Hillcrest Library", "Ironwood Brewing", "Maple Leaf Daycare", "Oceanic Imports", "Prairie Dental", "Quarry Climbing", "Rosewood Salon"],
}
METHODS = ["ACH", "Check", "Card", "Wire"]

# Per case: (invoice id form, first number, [(charge, [payments]), ...]); a payment below 0 is a refund.
PLANS = {
    "001": ("INV-{}", 2041, [("1250.00", ["1250.00"]), ("480.00", ["200.00", "150.00"]), ("2975.50", []),
                             ("615.25", ["615.25"]), ("89.99", ["50.00"]), ("1340.00", ["1000.00", "340.00"])]),
    "002": ("{}", 7310, [("860.00", ["860.00", "-120.00"]), ("1499.00", ["1499.00"]), ("325.40", ["300.00"]),
                         ("2200.00", ["1100.00", "1100.00", "-250.00"]), ("74.50", []), ("990.00", ["990.00"]),
                         ("412.75", ["412.75", "-412.75"])]),
    "003": ("A-{}", 1180, [("3600.00", ["3600.00", "150.00"]), ("945.00", ["945.00"]), ("1275.00", ["600.00"]),
                           ("520.00", ["540.00"]), ("2480.00", ["2480.00"]), ("310.00", []),
                           ("1890.00", ["1000.00", "1000.00"]), ("760.25", ["760.25"])]),
    "004": ("{:06d}", 412, [("540.00", ["540.00"]), ("1820.00", ["900.00"]), ("265.10", []),
                            ("1105.00", ["1105.00"]), ("3300.00", ["3000.00", "500.00"]), ("98.40", ["98.40"])]),
    "005": ("SO-{}", 5520, [("0.00", []), ("1450.00", ["1450.00", "-200.00"]), ("680.00", ["700.00"]),
                            ("2310.00", ["2310.00"]), ("435.60", ["400.00"]), ("1200.00", ["1200.00", "-1200.00", "1000.00"]),
                            ("0.00", ["-35.00"])]),
}
PROMPTS = {
    "001": "I'm trying to close out October. I've attached the invoice and payment exports from our accounting app. Can you tell me where each invoice stands?",
    "002": "Our bookkeeper left and I need the balance on every invoice from these two exports, the invoices and the payments. Some of the payment rows are refunds we sent back. What does each invoice stand at now?",
    "003": "Can you reconcile the attached invoices against the payments for me? I want each invoice's remaining balance. I think a couple of clients paid too much.",
    "004": "Here are this quarter's invoices and the payments we've received, both attached. What's the balance on each invoice?",
    "005": "End of year cleanup. Please work out every invoice's balance from the attached invoice and payment exports from our billing system. There are a few refunds and a couple of no-charge visits in there.",
}

rng = random.Random(20261206)
for case, (form, first, plan) in PLANS.items():
    folder = TASK / "use-cases/files" / case
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    customers = [CUSTOMERS[case][k] for k in (3, 0, 5, 2, 4, 1)] if case == "001" else CUSTOMERS[case]
    invoices, payments = [], []
    for k, (charge, paid) in enumerate(plan):
        invoice = form.format(first + k)
        customer = customers[k % len(customers)]
        day = 2 + 3 * k
        invoices.append([invoice, customer, f"2026-10-{day:02d}", charge])
        for j, amount in enumerate(paid):
            when = f"2026-{10 + (day + 12 + 6 * j) // 31:02d}-{(day + 12 + 6 * j) % 31 + 1:02d}"
            payments.append([when, invoice, customer, "Refund" if amount.startswith("-") else rng.choice(METHODS), amount])
    if case == "001":
        invoices.sort(key=lambda row: row[1])  # the app exports by customer
    payments.sort(key=lambda row: row[0])
    for name, header, rows in (("invoices.csv", ["Invoice", "Customer", "Date", "Amount"], invoices),
                               ("payments.csv", ["Date", "Invoice", "Customer", "Method", "Amount"], payments)):
        with open(folder / name, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
         "files": {name: f"use-cases/files/{case}/{name}" for name in ("invoices.csv", "payments.csv")}},
        indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("{case}")


def check(run):
    return check_answer(run, "{case}")
''', encoding="utf-8")
    print(case, answer(case))


def mistaken(case, mistake):
    """The answer with one plausible mistake, worked in floating-point dollars as a careless reader would."""
    def read(name):
        with open(TASK / "use-cases/files" / case / name, newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))
    invoices = read("invoices.csv")
    balance = {row["Invoice"]: float(row["Amount"]) for row in invoices}
    for row in read("payments.csv"):
        amount = float(row["Amount"])
        if mistake == "refunds as payments":
            amount = abs(amount)
        if mistake == "refunds ignored" and amount < 0:
            continue
        balance[row["Invoice"]] -= amount
    order = [row["Invoice"] for row in invoices]
    if mistake == "sorted by invoice":
        order = sorted(order)
    lines = []
    for key in order:
        value = max(balance[key], 0.0) if mistake == "overpaid as zero" else balance[key]
        if mistake == "settled left out" and abs(value) < 0.005:
            continue
        name = str(int(key)) if mistake == "invoice as number" and key.isdigit() else key
        lines.append(f"{name} {value + 0.0:.2f}".replace(" -0.00", " 0.00"))
    return lines


for mistake in ("refunds as payments", "refunds ignored", "sorted by invoice", "overpaid as zero", "settled left out",
                "invoice as number", "none"):
    changed = [case for case in PLANS if mistaken(case, mistake) != answer(case)]
    print(f"{mistake}: changes cases {changed}")
    assert bool(changed) == (mistake != "none"), mistake
for cache in (TASK / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
