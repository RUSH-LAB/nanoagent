"""Wrote pc-claim-allocation's first five cases; superseded for 001, 004 and 005, whose lines now live in their verifiers and are printed as PDF statements by statements.py. Do not rerun as is. Original note: writes the cases (line files, use cases, verifiers) and prints each case's answer next to
what its plausible misreading gives. Run from the repo root."""

import csv
import json
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

TASK = Path("tasks/pc-claim-allocation")
sys.path.insert(0, str(TASK / "verifiers"))
from claims import allocate, answer, lines_of  # noqa: E402

FILES = {
    "001": {"eob.csv": (["Service", "Billed", "Allowed"], [
        ["Emergency room facility", "2,480.00", "1,312.40"], ["Emergency physician", "890.00", "402.15"],
        ["CT head without contrast", "1,650.00", "611.80"], ["Lab panel", "340.00", "96.25"]])},
    "002": {"estimate.csv": (["Item", "Billed", "Allowed"], [
        ["Body labor", "1,840.00", "1,620.00"], ["Parts (bumper cover, headlamp, bracket)", "2,315.50", "2,104.75"],
        ["Paint and materials", "690.00", "612.00"]])},
    "003": {
        "claims.csv": (["Claim", "Type", "Deductible", "Deductible used", "Coinsurance", "Cap"], [
            ["H-2291", "health", "2,000.00", "2,400.00", "10%", "10,000.00"],
            ["A-0874", "auto", "1,000.00", "", "", "8,000.00"],
            ["H-2302", "health", "500.00", "0.00", "30%", "400.00"]]),
        "lines.csv": (["Claim", "Line", "Billed", "Allowed"], [
            ["H-2291", "Office visit", "210.00", "148.37"], ["H-2291", "Lab work", "95.00", "61.50"],
            ["A-0874", "Towing", "350.00", "350.00"], ["A-0874", "Collision repair", "2,900.00", "2,640.00"],
            ["H-2302", "MRI knee", "3,200.00", "1,180.00"], ["H-2302", "Orthopedic consult", "400.00", "265.00"]])},
    "004": {"eob.csv": (["Date", "Service", "Billed", "Allowed"], [
        ["2027-02-03", "Physiotherapy assessment", "185.00", "142.30"]]
        + [[f"2027-02-{day:02d}", "Physiotherapy session", "140.00", "122.00"] for day in (8, 12, 17, 22, 26)]
        + [["2027-03-01", "Physiotherapy session", "140.00", "122.00"], ["2027-03-01", "Knee brace", "300.00", "250.00"]])},
    "005": {"itemized_bill.csv": (["Description", "Billed", "Allowed"], [
        ["Room and board, 3 nights", "14,850.00", "9,120.00"], ["Surgery, laparoscopic cholecystectomy", "22,400.00", "13,560.40"],
        ["Anesthesia", "4,100.00", "2,215.00"], ["Pharmacy", "1,870.00", "942.18"]])},
}
PROMPTS = {
    "001": "Got the EOB for my ER visit (claim 88-4471), it's in eob.csv. My deductible is $1,500 and I'd already met "
           "$1,150 of it this year, then 20% coinsurance, and the plan pays at most $5,000 for an ER visit. The hospital "
           "billed way more than the allowed amounts. How much does the insurer pay and how much do I owe?",
    "002": "I rear-ended someone last week and the body shop's estimate with the insurer's allowed amounts is in "
           "estimate.csv. Claim number is AU-55102. My collision deductible is $500 and I already paid $300 of "
           "deductible on the windshield claim back in March, so I figure I only owe $200 more this time? Policy pays "
           "up to $15,000. What's the split between me and the insurer?",
    "003": "Can you allocate this morning's batch? Claim terms are in claims.csv and the line items in lines.csv. I need "
           "the insurer and member share for each claim.",
    "004": "My physio claim (PT-20931) finally processed, EOB attached as eob.csv. Plan is $250 deductible (nothing "
           "used yet this year), 15% coinsurance, and therapy is capped at $3,000 per claim. What's my share?",
    "005": "My mom's gallbladder surgery bill came in. The itemized bill with the allowed amounts is itemized_bill.csv, "
           "claim IP-70318. Her plan: $1,000 deductible with $400 already met, 20% coinsurance, and the plan pays at "
           "most $15,000 per admission. What does insurance cover and what is she on the hook for?",
}
# case: [(claim id, category, file, deductible, used, coinsurance bps, cap)], as the prompt or claims.csv states
CLAIMS = {
    "001": [("88-4471", "health", "eob.csv", 150000, 115000, 2000, 500000)],
    "002": [("AU-55102", "auto", "estimate.csv", 50000, 30000, 0, 1500000)],
    "003": [("H-2291", "health", "lines.csv", 200000, 240000, 1000, 1000000),
            ("A-0874", "auto", "lines.csv", 100000, 0, 0, 800000),
            ("H-2302", "health", "lines.csv", 50000, 0, 3000, 40000)],
    "004": [("PT-20931", "health", "eob.csv", 25000, 0, 1500, 300000)],
    "005": [("IP-70318", "health", "itemized_bill.csv", 100000, 40000, 2000, 1500000)],
}
WHAT = {"001": "the patient owes nothing of the billed-minus-allowed difference.",
        "002": "the auto deductible is per event: the $300 paid on an earlier claim does not reduce it.",
        "003": "a batch: deductible used past its amount, an auto claim, a binding cap.",
        "004": "the coinsurance lands on an exact half cent, which rounds up.",
        "005": "the per-admission cap binds."}
VERIFIER = '''"""Use case {case} of pc-claim-allocation: {what}"""

from claims import answer, check_answer, lines_of

# Each claim's terms as the {source} states them, in cents and basis points; its lines from the case's {file}.
EXPECTED = answer([
{rows}
])


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, files in FILES.items():
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    for name, (header, rows) in files.items():
        with (folder / name).open("w", encoding="utf-8", newline="") as handle:
            csv.writer(handle).writerows([header, *rows])
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
            "files": {name: f"use-cases/files/{case}/{name}" for name in files}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    batch = "claims.csv" in files
    rows = "\n".join(f'    ("{claim}", "{kind}", lines_of("{case}", "{file}"{f', "{claim}"' if batch else ''}), {d}, {u}, {b}, {c}),'
                     for claim, kind, file, d, u, b, c in CLAIMS[case])
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(
        case=case, what=WHAT[case], source="claims.csv" if batch else "prompt", file=CLAIMS[case][0][2], rows=rows),
        encoding="utf-8")
    claims = [(claim, kind, lines_of(case, file, claim if batch else None), d, u, b, c)
              for claim, kind, file, d, u, b, c in CLAIMS[case]]
    print(case, answer(claims))
    for claim, kind, lines, d, u, b, c in claims:
        billed = sum(line[0] for line in lines)
        insurer, patient = allocate(kind, lines, d, u, b, c)
        allowed = sum(line[1] for line in lines)
        remainder = allowed - min(max(d - (0 if kind == "auto" else u), 0), allowed)
        even = int((Decimal(remainder) * b / 10000).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
        print("   ", claim, "balance-billed patient", patient + billed - allowed,
              "| used subtracted", allocate("health", lines, d, u, 0, c) if kind == "auto" else "-",
              "| half-even coinsurance", even, "| no cap", allocate(kind, lines, d, u, b, 10**12))
