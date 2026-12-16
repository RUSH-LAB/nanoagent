import csv
import json
import re
from pathlib import Path


def amount(text):
    value = text.strip().replace("$", "").replace(",", "")
    if value in ("—", "-"):
        return 0
    if value.startswith("(") and value.endswith(")"):
        return -int(value[1:-1])
    return int(value)


def answer_lines(path, company, labels):
    with path.open(newline="", encoding="utf-8") as stream:
        next(csv.reader(stream))
        rows = list(csv.DictReader(stream))

    def select(**fields):
        matches = [row for row in rows if all(row[k] == v for k, v in fields.items())]
        if len(matches) != 1:
            raise ValueError(f"Expected one row for {fields}, found {len(matches)}")
        return matches[0]

    if company == "ford":
        row = select(category="company_excluding_ford_credit", subcategory="total")
        annual = [amount(row[y]) for y in ("2025", "2026")]
        values = annual + [sum(annual)]
    elif company == "disney":
        row = select(fiscal_year="2025")
        values = [amount(row["total_borrowings"]), amount(row["interest"])]
    elif company == "fedex":
        principal = sum(amount(r["debt_principal"]) for r in rows
                        if r["year"].isdigit() or r["year"] == "thereafter")
        adj = amount(select(year="discount_and_debt_issuance_costs")["debt_principal"])
        values = [principal, adj, principal + adj]
    elif company == "caterpillar":
        changes = []
        for business in ("machinery,_energy_&_transportation", "financial_products"):
            row = select(millions_of_dollars=business)
            changes.append(amount(row["2028"]) - amount(row["2027"]))
        values = changes + [sum(changes)]
    else:
        raise ValueError(f"Unknown company: {company}")
    return [f"{label}: {value}" for label, value in zip(labels, values, strict=True)]


def grade(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text())["entries"]
    replies = [e["content"] for e in entries if e["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    lines = [s.strip() for s in blocks[-1].splitlines() if s.strip()] if blocks else []
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"Expected {len(expected)} answer lines"}
    for line, target in zip(lines, expected):
        label, value = target.split(": ", 1)
        got_label, sep, got = line.partition(":")
        valid = re.fullmatch(r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)", got.strip())
        if not sep or got_label.strip() != label or not valid or int(got.replace(",", "")) != int(value):
            return {"correct": False, "reason": f"Expected {target!r}, received {line!r}"}
    return {"correct": True, "reason": "Every requested figure agrees with the filing"}
