"""The plugin's fixed rules, restated here because the verifier may not import the plugin's own code.

They must agree with src/plugin/ledger.py, src/plugin/reconcile.py and src/plugin/tools.py;
tests/test_rules.py checks that they do. Dates are counted without the datetime module, which the
verifier may not import.
"""

import hashlib
import json
import re

GENERATOR_VERSION = 1
CASES = 1000
FIRST_YEAR = 2025
MIN_LINES = 12
MAX_LINES = 16
MAX_ENTRIES_SHOWN = 24
DATE_WINDOW = 3
MAX_ENTRIES = 2
ACCOUNT = "Northwind Print & Design Studio, business checking account ending 4821"
# processor -> (name, basis points of the card payment, fixed cents)
FEES = {"stripe": ("Stripe", 290, 30), "square": ("Square", 260, 15), "paypal": ("PayPal", 349, 49)}
RECEIPT_DIR = "ledger-reconcile"
RECEIPT_FORMAT = 1
RECEIPT_FIELDS = frozenset(
    ["plugin", "format", "run", "case", "generator", "case_sha256", "saved_at", "matches", "unmatched_bank", "unmatched_books"]
)
RUN_TOKEN = re.compile(r"[0-9a-f]{16}")
RECEIPT_PATH = re.compile(r"ledger-reconcile/([0-9a-f]{16})/case-(0|[1-9][0-9]{0,3})\.json")
STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}Z")
DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
SHA256 = re.compile(r"[0-9a-f]{64}")
BANK_ID = re.compile(r"b[0-9]{2}")
ENTRY_ID = re.compile(r"e[0-9]{2}")
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def in_range(case):
    return 0 <= case < CASES


def leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def month_days(year, month):
    return 29 if month == 2 and leap(year) else MONTH_DAYS[month - 1]


def period(case):
    """The case's first and last day: case 0 is January 2025, and the months cycle over two years."""
    year = FIRST_YEAR + (case // 12) % 2
    month = case % 12 + 1
    return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{month_days(year, month):02d}"


def valid_date(text):
    found = DATE.fullmatch(text)
    if not found:
        return False
    year, month, day = (int(part) for part in found.groups())
    return 1 <= month <= 12 and 1 <= day <= month_days(year, month)


def day_number(text):
    """Days since 0001-01-01 counted from 1, as date.toordinal() counts them."""
    year, month, day = (int(part) for part in text.split("-"))
    before = year - 1
    days = before * 365 + before // 4 - before // 100 + before // 400
    days += sum(MONTH_DAYS[: month - 1]) + (1 if month > 2 and leap(year) else 0)
    return days + day


def to_cents(amount):
    return round(amount * 100)


def exact_cents(amount):
    """Whether ``amount`` is a whole number of cents."""
    return abs(amount * 100 - round(amount * 100)) < 1e-6


def dollars(cents):
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"


def fee(cents, points, fixed):
    return (cents * points + 5000) // 10000 + fixed


def problems(lines, entries, fees, matches, unmatched_bank, unmatched_books):
    """Every rule a reconciliation breaks, in a fixed order, each naming the ids it is about.

    lines: bank id -> (date, cents, processor or None); entries: entry id -> (date, cents);
    fees: processor -> (name, basis points, fixed cents); matches: [(bank id, [entry ids])].
    """
    found = []
    uses = {}
    for bank, paid in matches:
        uses[bank] = uses.get(bank, 0) + 1
        for entry in paid:
            uses[entry] = uses.get(entry, 0) + 1
    for item in unmatched_bank:
        uses[item] = uses.get(item, 0) + 1
    for item in unmatched_books:
        uses[item] = uses.get(item, 0) + 1
    for bank, paid in matches:
        if bank not in lines:
            found.append(f"{bank} is not a bank line of this case")
        found += [f"{entry} is not a book entry of this case" for entry in paid if entry not in entries]
    found += [f"{item} is not a bank line of this case" for item in unmatched_bank if item not in lines]
    found += [f"{item} is not a book entry of this case" for item in unmatched_books if item not in entries]
    found += [f"{item} is used {count} times; use each id once" for item, count in sorted(uses.items()) if count > 1]
    found += [f"{item} is in no match and not in unmatched_bank" for item in sorted(lines) if item not in uses]
    found += [f"{item} is in no match and not in unmatched_books" for item in sorted(entries) if item not in uses]
    splits = []
    for bank, paid in matches:
        if not 1 <= len(paid) <= MAX_ENTRIES:
            found.append(f"{bank}: a match pays one or two entries, not {len(paid)}")
        elif len(paid) == MAX_ENTRIES:
            splits.append(bank)
    if len(splits) > 1:
        found.append(f"{', '.join(splits)} each pay two entries; only one bank line in a case does")
    for bank, paid in matches:
        if bank not in lines or not paid or any(entry not in entries for entry in paid):
            continue
        when, cents, processor = lines[bank]
        for entry in paid:
            lag = day_number(when) - day_number(entries[entry][0])
            if not 0 <= lag <= DATE_WINDOW:
                found.append(
                    f"{bank} ({when}) cannot pay {entry} ({entries[entry][0]}): a bank line posts 0 to 3 days after"
                    " the entries it pays"
                )
        named = " + ".join(paid)
        if processor is None:
            total = sum(entries[entry][1] for entry in paid)
            if total != cents:
                verb = "is" if len(paid) == 1 else "total"
                found.append(f"{bank} is {dollars(cents)}, but {named} {verb} {dollars(total)}")
        else:
            name, points, fixed = fees[processor]
            total = sum(entries[entry][1] - fee(entries[entry][1], points, fixed) for entry in paid)
            if total != cents:
                rate = f"{points // 100}.{points % 100:02d}".rstrip("0").rstrip(".")
                found.append(
                    f"{bank} is a {name} payout of {dollars(cents)}, but {named} less {name}'s fee ({rate}% + "
                    f"${dollars(fixed)} each) come to {dollars(total)}"
                )
    return found


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest(receipt):
    return sha256_text(canonical(receipt))


def rule_inputs(key):
    """The answer key's case as problems() takes it."""
    lines = {line.id: (line.date, to_cents(line.amount), line.processor.value if line.processor else None) for line in key.lines}
    entries = {entry.id: (entry.date, to_cents(entry.amount)) for entry in key.entries}
    return lines, entries, FEES


def case_sha256(key):
    """SHA-256 of the case as the read tools show it, from the answer key's copy of it."""
    shown = {
        "case": key.case,
        "generator": key.generator,
        "account": key.account,
        "period": [key.period_start, key.period_end],
        "fee_rules": [[rule.processor.value, round(rule.percent * 100), to_cents(rule.fixed)] for rule in key.fee_rules],
        "lines": [
            [line.id, line.date, line.descriptor, to_cents(line.amount), line.processor.value if line.processor else None]
            for line in key.lines
        ],
        "entries": [[entry.id, entry.date, entry.memo, entry.vendor, to_cents(entry.amount)] for entry in key.entries],
    }
    return sha256_text(canonical(shown))


def fee_rules_match(rules):
    """Whether the shown fee rules are exactly FEES, in order."""
    shown = [(rule.processor.value, round(rule.percent * 100), to_cents(rule.fixed)) for rule in rules]
    return shown == [(processor, points, fixed) for processor, (_name, points, fixed) in FEES.items()]


def ids(prefix, count):
    return [f"{prefix}{n:02d}" for n in range(1, count + 1)]


def dated_problem(items, start, end):
    """What is wrong with the items' dates: each a real date in the period, in date order; None when nothing is."""
    previous = start
    for item in items:
        if not valid_date(item.date):
            return f"{item.id}'s date {item.date} is not a date"
        if not start <= item.date <= end:
            return f"{item.id}'s date {item.date} is outside {start} to {end}"
        if item.date < previous:
            return f"{item.id} is out of date order"
        previous = item.date
    return None
