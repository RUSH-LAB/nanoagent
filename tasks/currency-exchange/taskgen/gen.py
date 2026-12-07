"""Writes currency-exchange: the student's verifier/checks.py as the solver, verifiers/ecb.py with the facts the live
ECB service gives for the cases (every publication day, and the cases' currencies' rates, from eurofxref-hist.zip,
downloaded once here; checked against the student's frozen snapshot where they overlap), five cases and their
verifiers, and checks that every plausible mistake changes some case:
python3 gen.py <repo> <dir holding the downloaded eurofxref-hist.csv>"""

import csv
import importlib.util
import json
import sys
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

REPO, DOWNLOAD = Path(sys.argv[1]), Path(sys.argv[2])
SUB = REPO / "submissions/currency-exchange/verifier"
TASK = REPO / "tasks/currency-exchange"
HOSTS = ["www.ecb.europa.eu", "data-api.ecb.europa.eu"]

# Each case: amount, from and to currency codes, date, as the student's expected() takes them, and the prompt.
CASES = {
    "001": ("1000", "USD", "JPY", "2015-03-14",
            "How much was 1000 US dollars in Japanese yen on March 14, 2015, using the ECB reference rates?"),
    "002": ("850", "GBP", "EUR", "2020-12-25",
            "I got paid £850 on Christmas Day 2020 and my accountant wants it in euros at the ECB rate. What's the "
            "figure?"),
    "003": ("2500", "CHF", "USD", "2019-04-19",
            "Converting an old invoice: 2500 Swiss francs to US dollars on April 19, 2019. ECB reference rate please."),
    "004": ("12000", "RUB", "EUR", "2022-06-01",
            "what were 12000 russian rubles worth in euros on 1 June 2022, at the european central bank's rate?"),
    "005": ("212.50", "EUR", "SEK", "2018-09-14",
            "The conference fee was 212.50 euros, paid on 14 September 2018, and my Swedish employer reimburses in "
            "kronor at the ECB reference rate of the payment day. How much should I claim?"),
}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


snapshot = load("snapshot", SUB / "data.py")
with open(DOWNLOAD / "eurofxref-hist.csv", newline="", encoding="utf-8") as f:
    rows = [row for row in csv.DictReader(f)]
rows.sort(key=lambda row: row["Date"])
dates = [row["Date"] for row in rows]


def rate_text(value):
    value = (value or "").strip()
    return "-" if value in ("", "N/A") else value


codes = ["CHF", "GBP", "JPY", "RUB", "SEK", "USD"]  # the currencies the cases name, besides the euro
live = {code: [rate_text(row.get(code)) for row in rows] for code in codes}
# The live service and the student's snapshot agree on every day they share.
old_days = snapshot.DATES.split()
for code in codes:
    old = dict(zip(old_days, snapshot.RATES[code].split()))
    for day, value in zip(dates, live[code]):
        if day in old and Decimal(old[day] if old[day] != "-" else 0) != Decimal(value if value != "-" else 0):
            raise SystemExit(f"{code} {day}: live {value} but the snapshot has {old[day]}")
    missing = sorted(set(old_days) - set(dates))
    if missing:
        raise SystemExit(f"the live service lacks snapshot days {missing[:5]}")

text = ['"""The facts the ECB service (eurofxref-hist.zip, www.ecb.europa.eu) gives for the cases, saved once by',
        "tasks/currency-exchange/taskgen/gen.py in the student's data.py form: the currencies and their",
        'names (the student\'s), every publication day, and the rates of the currencies the cases use."""', "",
        f"CURRENCIES = {snapshot.CURRENCIES!r}", "", f'DATES = "{" ".join(dates)}"', "", "RATES = {"]
text += [f'    "{code}": "{" ".join(live[code])}",' for code in codes] + ["}", ""]
(TASK / "verifiers").mkdir(parents=True, exist_ok=True)
(TASK / "verifiers/ecb.py").write_text("\n".join(text), encoding="utf-8")

VERIFIER = '''"""Use case {n} of currency-exchange."""

from rates import check_conversion, conversion

# What the person asks: the amount, the two currencies (as ISO codes), the date.
AMOUNT, FROM, TO, DATE = {amount!r}, {source!r}, {target!r}, {date!r}
EXPECTED = conversion(AMOUNT, FROM, TO, DATE)


def check(run):
    return check_conversion(run, EXPECTED)
'''
for n, (amount, source, target, date, prompt) in CASES.items():
    (TASK / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, amount=amount, source=source, target=target, date=date), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "hosts": HOSTS}
    (TASK / "use-cases").mkdir(exist_ok=True)
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")

# Plausible mistakes, on the saved facts.
sys.path.insert(0, str(TASK / "verifiers"))
import rates  # noqa: E402

days = dates
rate = {code: dict(zip(days, live[code])) for code in codes}


def misread(amount, a, b, date, *, next_day=False, back_to_rate=False, rounding=ROUND_HALF_UP, inverted=False):
    earlier = [d for d in days if d <= date]
    later = [d for d in days if d >= date]
    day = later[0] if next_day and date not in days else earlier[-1]

    def r(code, d):
        return "1" if code == "EUR" else rate[code][d]
    if back_to_rate:
        while r(a, day) == "-" or r(b, day) == "-":
            day = days[days.index(day) - 1]
    if r(a, day) == "-" or r(b, day) == "-":
        return ["No rate"]
    ra, rb = Decimal(r(a, day)), Decimal(r(b, day))
    value = Decimal(amount) * (ra / rb if inverted else rb / ra)
    return [f"Rate date: {day}", f"Converted: {value.quantize(Decimal('0.01'), rounding=rounding)} {b}"]


MISTAKES = {"the next publication day for a closed day": {"next_day": True},
            "an older rate used when the day has none": {"back_to_rate": True},
            "rounded half to even": {"rounding": ROUND_HALF_EVEN}, "cut to the cent": {"rounding": ROUND_DOWN},
            "the rates the wrong way round": {"inverted": True}}
bad = False
for n, (amount, source, target, date, _) in CASES.items():
    expected = rates.conversion(amount, source, target, date)
    assert expected == misread(amount, source, target, date), (n, expected)
    print(n, expected)
for mistake, kw in MISTAKES.items():
    changed = [n for n, c in CASES.items() if misread(*c[:4], **kw) != misread(*c[:4])]
    print(f"{mistake:44} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
