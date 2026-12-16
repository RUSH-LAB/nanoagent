"""The solver shared by the library-fines verifiers: a patron's charges from their borrowing history and the library's fines page."""

import csv
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

LOAN = re.compile(r"^(.+?): (\d+) days, (?:(no fines)|(.+?) a day, up to \$(\d+)\.(\d\d) per item)\s*$", re.M)
CENTS_RATE = re.compile(r"^(\d+) cents$")
DOLLAR_RATE = re.compile(r"^\$(\d+)\.(\d\d)$")
GRACE = re.compile(r"^Grace period: (?:none|(\d+) open days?\b.*)$", re.M)
LOST = re.compile(r"^Lost items: .*?\$(\d+)\.(\d\d) processing fee.*$", re.M)
CLOSED = re.compile(r"^Closed every (.+)$", re.M)
HOLIDAYS = re.compile(r"^Holiday closures in (\d{4}): (.+)$", re.M)
DAY = re.compile(rf"({'|'.join(MONTHS)}) (\d{{1,2}})")


def one(pattern, text, what):
    found = pattern.findall(text)
    if len(found) != 1:
        raise ValueError(f"the fines page has {len(found)} {what} lines")
    return found[0]


def singular(label):
    label = label.strip().lower()
    return label[:-1] if label.endswith("s") else label


def rules(case):
    """The loan periods, fines, grace, lost-item fee and closed days on case's fines page."""
    text = (FILES / case / "fines-policy.txt").read_text(encoding="utf-8")
    formats = {}
    for label, days, free, rate, dollars, pennies in LOAN.findall(text):
        if free:
            daily, cap = 0, 0
        elif match := CENTS_RATE.match(rate):
            daily, cap = int(match[1]), int(dollars) * 100 + int(pennies)
        elif match := DOLLAR_RATE.match(rate):
            daily, cap = int(match[1]) * 100 + int(match[2]), int(dollars) * 100 + int(pennies)
        else:
            raise ValueError(f"unreadable daily fine {rate!r}")
        formats[singular(label)] = (int(days), daily, cap)
    if not formats:
        raise ValueError("the fines page lists no loan periods")
    grace = one(GRACE, text, "grace period")
    dollars, pennies = one(LOST, text, "lost items")
    year, listed = one(HOLIDAYS, text, "holiday closures")
    closed_weekdays = {WEEKDAYS.index(name) for name in re.findall("|".join(WEEKDAYS), one(CLOSED, text, "closed every"))}
    holidays = {date(int(year), MONTHS.index(month) + 1, int(day)) for month, day in DAY.findall(listed)}
    return {
        "formats": formats,
        "grace": int(grace or 0),
        "fee": int(dollars) * 100 + int(pennies),
        "closed": lambda day: day.weekday() in closed_weekdays or day in holidays,
    }


def history(case):
    with (FILES / case / "borrowing-history.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        row["Date"] = datetime.strptime(row["Date"], "%m/%d/%Y").date()
        row["Amount"] = round(float(row["Amount"]) * 100) if row["Amount"] else 0
    return rows


def open_on_or_after(day, rule):
    while rule["closed"](day):
        day += timedelta(days=1)
    return day


def overdue_days(due, returned, rule):
    """The open days after due, up to and including returned."""
    return sum(not rule["closed"](due + timedelta(days=n)) for n in range(1, (returned - due).days + 1))


def fine(loan, returned, rule):
    days = overdue_days(loan["due"], returned, rule)
    if days <= rule["grace"]:
        return 0
    return min(days * loan["daily"], loan["cap"])


def charges(case):
    """Each barcode's charge, in order of its first checkout, and the payments."""
    rule = rules(case)
    loans, charged, paid = {}, {}, 0
    for row in history(case):
        activity, barcode, day = row["Activity"], row["Barcode"], row["Date"]
        if activity == "Payment":
            paid += row["Amount"]
            continue
        if activity == "Checked out":
            period, daily, cap = rule["formats"][singular(row["Format"])]
            loans[barcode] = {"period": period, "daily": daily, "cap": cap, "lost": None}
            loans[barcode]["due"] = open_on_or_after(day + timedelta(days=period), rule)
            charged.setdefault(barcode, 0)
            continue
        loan = loans[barcode]
        if activity == "Renewed":
            loan["due"] = open_on_or_after(day + timedelta(days=loan["period"]), rule)
        elif activity == "Declared lost":
            loan["lost"] = row["Amount"]
        elif activity == "Returned":
            charged[barcode] += fine(loan, day, rule) + (rule["fee"] if loan["lost"] is not None else 0)
            del loans[barcode]
        else:
            raise ValueError(f"unknown activity {activity!r}")
    for barcode, loan in loans.items():
        if loan["lost"] is not None:
            charged[barcode] += loan["lost"] + rule["fee"]
    return charged, paid


def money(amount):
    return f"{amount // 100}.{amount % 100:02d}"


def solve(case):
    """The answer lines for case: each charged item, then the charges, payments and what is owed."""
    charged, paid = charges(case)
    total = sum(charged.values())
    if paid > total:
        raise ValueError(f"case {case} pays more than it is charged")
    lines = [f"{barcode}: {money(amount)}" for barcode, amount in charged.items() if amount]
    return [*lines, f"Charges: {money(total)}", f"Paid: {money(paid)}", f"Owed: {money(total - paid)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def norm(line):
    return re.sub(r"\s+", " ", line.strip())


def check(run, expected):
    """Whether the run's final reply ends with exactly the expected answer lines, whitespace aside."""
    try:
        got = answer_lines(run)
    except (OSError, ValueError, KeyError, TypeError) as error:
        return {"correct": False, "reason": f"the transcript can't be read: {error}"}
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before the line {want!r}"}
        if norm(got[index]) != norm(want):
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got) - len(expected)} extra lines, starting {got[len(expected)]!r}"}
    return {"correct": True, "reason": "every item's charge and the totals are right"}
