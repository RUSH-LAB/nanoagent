"""Write cash-flow-bridge-auditor's statements and verifiers, and check that every plausible mistake changes some case.

Run: <repo>/.venv/bin/python gen.py <repo>
"""

import sys
from decimal import Decimal
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/cash-flow-bridge-auditor"
sys.path.insert(0, str(TASK / "verifiers"))
import bridge  # noqa: E402
from contract import BridgeField  # noqa: E402
from fixtures import bridge as records  # noqa: E402

FIELDS = list(bridge.NAMES)
# Prior-year totals (thousands): opening, operating, investing, financing, fx; closing follows. Its closing must be
# the 2024 opening.
PRIOR = {
    "Aurora Media": (82000, 41000, -30000, 9000, -2000),
    "Beacon Labs": (12000, -18000, -4000, 10000, 0),
    "Cedar Shipping": (176000, 44000, -25000, 3000, 2000),
    "Delta Arts": (47500, 4100, -1800, 0, 200),
}
# Detail lines (thousands): depreciation, working capital change, tax paid, capex, borrowings, dividends.
DETAIL = {
    "Aurora Media": (12000, 9000, 1000, 26000, 25000, 5000),
    "Beacon Labs": (900, -2400, 0, 21000, 50000, 0),
    "Cedar Shipping": (21500, -3200, 4800, 52000, 0, 10000),
    "Delta Arts": (1400, 300, 600, 3000, 2000, 0),
}


def cell(value: int) -> str:
    if value == 0:
        return "-"
    text = f"{abs(value):,}"
    return f"({text})" if value < 0 else text


def lines(company, totals, detail, label_sign):
    """The statement's rows for one year: (label, value)."""
    opening, op, inv, fin, fx = totals
    dep, wc, tax, capex, borrow, divs = detail
    generated = op + tax
    rows = [
        ("Cash flows from operating activities", None),
        ("Profit before tax", generated - dep - wc),
        ("Depreciation and amortisation", dep),
        ("Change in working capital", wc),
        ("Cash generated from operations", generated),
        ("Income taxes paid", -tax),
        (f"Net cash {label_sign(op)} operating activities", op),
        ("Cash flows from investing activities", None),
        ("Purchase of property, plant and equipment", -capex),
        ("Proceeds from sale of equipment", inv + capex),
        (f"Net cash {label_sign(inv)} investing activities", inv),
        ("Cash flows from financing activities", None),
        ("Proceeds from borrowings", borrow),
        ("Repayment of borrowings", fin - borrow + divs),
        ("Dividends paid", -divs),
        (f"Net cash {label_sign(fin)} financing activities", fin),
        ("Net increase (decrease) in cash and cash equivalents", op + inv + fin),
        ("Cash and cash equivalents at beginning of year", opening),
        ("Effect of exchange rate changes on cash and cash equivalents", fx),
        ("Cash and cash equivalents at end of year", opening + op + inv + fin + fx),
    ]
    return rows


def write_statement(company, path):
    current = [int(Decimal(row["value"]) * 1000) for row in records(company, "FY2024")]
    assert sum(current[:5]) == current[5]
    prior = PRIOR[company]
    assert sum(prior) == current[0], company
    sign = lambda value: "used in" if value < 0 else "from"  # noqa: E731
    now = lines(company, current[:5], DETAIL[company], sign)
    before = lines(company, prior, tuple(round(v * 0.8) for v in DETAIL[company]), sign)
    out = [company, "Consolidated statement of cash flows", "For the year ended 31 December 2024", "(in thousands of US dollars)", "", ",2024,2023"]
    for (label, value), (_, old) in zip(now, before):
        if value is None:
            out.append(label)
        else:
            out.append(f'"{label}","{cell(value)}","{cell(old)}"')
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


# Each case: the statement file, the company, the draft as the person writes it.
CASES = {
    "001": ("aurora_media_cash_flow_2024.csv", "Aurora Media", ["100", "45", "-20", "12", "-5", "135"]),
    "002": ("Beacon Labs FY24 cash flow statement.csv", "Beacon Labs", ["0", "-10", "-25", "55", "0", "20"]),
    "003": ("cedar_cfs_fy2024.csv", "Cedar Shipping", ["200.0", "30", "-40", "-10", "5.0", "185"]),
    "004": ("delta_arts_statement_of_cash_flows.csv", "Delta Arts", ["50", "0", "0", "0", "1.25", "50"]),
    "005": ("aurora_media_cash_flow_2024.csv", "Aurora Media", ["100", "50", "-20", "10", "-5", "140"]),
}


def answer(case, mistake=None):
    """The answer's lines with ``mistake`` (None follows the skill), from the statement rows and the draft."""
    name, company, draft = CASES[case]
    current = [int(Decimal(row["value"]) * 1000) for row in records(company, "FY2024")]
    prior = list(PRIOR[company]) + [sum(PRIOR[company])]
    if mistake == "prior-year":
        current = prior
    if mistake == "generated-not-net":
        current[1] += DETAIL[company][2]
    if mistake == "brackets-ignored":
        current = [abs(v) for v in current]
    statement = [Decimal(v) if mistake == "no-unit-change" else (Decimal(v) / 1000).normalize() for v in current]
    numbers = [Decimal(text) for text in draft]
    issues = [
        f"{bridge.NAMES[field]}: draft {draft[i]}, statement {format(statement[i], 'f')}"
        for i, field in enumerate(FIELDS)
        if (draft[i] != format(statement[i], "f") if mistake == "string-compare" else numbers[i] != statement[i])
    ]
    residual = numbers[5] - sum(numbers[:5])
    if mistake == "sign-reversed":
        residual = -residual
    text = format(residual.normalize() if mistake == "drop-decimals" and residual == residual.to_integral() else residual, "f")
    if mistake == "drop-decimals":
        text = str(int(residual)) if residual == residual.to_integral() else text
    closing = format(statement[5], "f")
    if mistake == "closing-from-draft":
        closing = format(sum(numbers[:5]), "f")
    if mistake == "balanced-is-fine" and residual == 0:
        issues = []
    return issues + [f"Corrected closing cash: {closing}", f"Residual: {text}"]


MISTAKES = ["prior-year", "generated-not-net", "brackets-ignored", "no-unit-change", "string-compare", "sign-reversed", "drop-decimals", "closing-from-draft", "balanced-is-fine"]

for case, (name, company, draft) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    write_statement(company, folder / name)
    figures = dict(zip(FIELDS, draft))
    want = bridge.expected(case, name, company, figures)
    assert answer(case) == want, (case, answer(case), want)
    print(case, " | ".join(want))
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of cash-flow-bridge-auditor: the draft its prompt gives, audited against {name}."""

from bridge import check_lines, expected
from contract import BridgeField

# The draft bridge as the prompt writes it, in USD million.
DRAFT = {{
{chr(10).join(f"    BridgeField.{field.name}: {value!r}," for field, value in figures.items())}
}}
EXPECTED = expected("{case}", {name!r}, {company!r}, DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
''',
        encoding="utf-8",
    )
for mistake in MISTAKES:
    hits = [case for case in CASES if answer(case, mistake) != answer(case)]
    assert hits, mistake
    print(f"{mistake:20} caught by {', '.join(hits)}")
assert BridgeField
