"""Build standex-flight-policy: the student's rules, world and scenarios modules copied into verifiers/ (relative
imports made absolute, contract.py cut to what they use), and per case the booking tool's export (search_results.csv,
one row per flight) of the student's scenario search, the use case and a verifier whose RECORD holds what the
coordinator's message says. Checks every verifier's answer is the student's answer key and every plausible shortcut
changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py

Every case's dates move with the run: the student's dates are stored counted from the case's booking day, which is the
run's date. The CSV and the prompt hold placeholders ({{+49d}}, {{-3d|%B %-d}}), the RECORD dated("+49d") calls and,
for a date in its text, render('... {{+53d|%B %-d}}', today)."""

import csv
import dataclasses
import datetime
import importlib
import io
import json
import re
import shutil
import subprocess
import sys
from enum import Enum
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = "standex-flight-policy"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
sys.path[:0] = [str(SUB / "src"), str(SUB), str(Path.cwd() / "benchmark")]
import rundate  # noqa: E402

rundate.today = datetime.date.today()
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
todo, done = ["rules", "world", "scenarios"], set()
while todo:
    name = todo.pop()
    if name in done:
        continue
    done.add(name)
    text = (SUB / "verifier" / f"{name}.py").read_text(encoding="utf-8")
    todo += re.findall(r"^from \.(\w+) import", text, re.M)
    text = re.sub(r"^from \.(\w+) import", r"from \1 import", text, flags=re.M)
    (OUT / "verifiers" / f"{name}.py").write_text(text, encoding="utf-8")
used = sorted({name.strip() for module in [*done, "booking"] for line in re.findall(
    r"^from contract import (\([^)]*\)|.+)$", (OUT / "verifiers" / f"{module}.py").read_text(encoding="utf-8"), re.M)
    for name in line.strip("()").split(",") if name.strip()})
subprocess.run([sys.executable, str(HERE / "trim_contract.py"),
                str(SUB / "contract.py"), str(OUT / "verifiers" / "contract.py"), *used], check=True)

CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Flight", "From", "Departs", "To",
          "Arrives", "Duration"]


def plain(value):
    if isinstance(value, Enum):
        return value.value
    if dataclasses.is_dataclass(value):
        return {field.name: plain(getattr(value, field.name)) for field in dataclasses.fields(value)}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


def export(offers):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    for offer in offers:
        assert not offer.return_segments
        for s in offer.segments:
            writer.writerow([offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents // 100}.{offer.fare_cents % 100:02d}",
                             "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
                             s.flight_number, s.origin, s.depart_local, s.destination, s.arrive_local,
                             f"{s.scheduled_minutes // 60}h {s.scheduled_minutes % 60:02d}m"])
    return out.getvalue()


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
SPOKEN = re.compile(r"(?:(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday), )?(" + "|".join(MONTHS) + r") (\d{1,2})\b")


class Code(str):
    """A RECORD value written as Python code."""

    def __repr__(self):
        return str(self)


def steps(when, booked):
    return f"{(when - booked).days:+d}d"


def spoken(text, booked):
    """text with each "Monday, April 12" or "April 12" a placeholder, its year the one nearest the booking day."""
    def placeholder(m):
        when = min((datetime.date(year, MONTHS.index(m.group(2)) + 1, int(m.group(3))) for year in (booked.year - 1, booked.year, booked.year + 1)),
                   key=lambda day: abs((day - booked).days))
        return "{{" + steps(when, booked) + ("|%A, %B %-d}}" if m.group(1) else "|%B %-d}}")
    return SPOKEN.sub(placeholder, text)


def relative(value, booked):
    """A RECORD value with its dates counted from the booking day."""
    if isinstance(value, dict):
        return {key: relative(item, booked) for key, item in value.items()}
    if isinstance(value, list):
        return [relative(item, booked) for item in value]
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d\d-\d\d( \d\d:\d\d)?", value):
        code = f'dated("{steps(datetime.date.fromisoformat(value[:10]), booked)}")'
        return Code(code + (f' + "{value[10:]}"' if len(value) > 10 else ""))
    if isinstance(value, str) and SPOKEN.search(value):
        return Code(f"render({spoken(value, booked)!r}, today)")
    return value


CASES = {
    "001": ("maple-onyx", "Graham Pike, one of our applications engineers, has the customer design review in San Francisco and needs to fly Boston to San Francisco on Tuesday, February 9. He wrote: \"I'd like to leave around 8 in the morning. Nonstop or a connection, whatever the policy calls for.\" Economy. The search results are attached. Which one do I book?"),
    "002": ("gorse-lumen", "Hannah Okafor (Channel Marketing Manager) is going to the regional distributor meeting in Miami, Boston to Miami on Tuesday, January 26. Her note: \"I'd like premium economy if I'm allowed it on this flight, otherwise regular economy.\" No sign-offs on file. Search results attached. What should I book?"),
    "003": ("kiln-meadow", "Rita Szabo, our purchasing manager, has a supplier visit in Atlanta and flies Boston to Atlanta on Thursday, January 14. She asked: \"Please put me on Delta, I collect their miles.\" Economy, no particular time. The search is attached. Which flight do I buy?"),
    "004": ("rowan-slate", "Nora Alvarez in Marketing Communications is working our booth at the trade show in Las Vegas, and her husband Ben would like to come along and see the sights while she's working. Can I book his flight, Boston to Las Vegas on Tuesday, March 9, economy, on the company account? Search results attached."),
    "005": ("willow-gale", "Arjun Mehta, Supplier Development Manager, needs Chicago O'Hare to Hong Kong on Monday, February 22, for the supplier development program. He said: \"Business class please, it's a very long flight.\" Nobody has signed anything for this trip yet. The search results are attached. What do I do?"),
}
VERIFIER = '''"""Use case {n} of standex-flight-policy: the student's scenario {sid}."""

from booking import check_answer, dated, expected
{rundate}
# What the coordinator's message says, as the student's trip record.
RECORD = {record}
EXPECTED = expected("{n}", RECORD)


def check(run):
    return check_answer(run, "{n}", RECORD)
'''
keys = {}
for n, (sid, prompt) in CASES.items():
    trip, offers, slots, key = answer_key(scenario(sid))
    record = plain(trip)
    for field in ("origin", "destination"):
        record[field] = record[field]["code"]
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    booked = datetime.date.fromisoformat(record["booking_date"])
    csv_text = re.sub(r"\d{4}-\d\d-\d\d", lambda m: "{{" + steps(datetime.date.fromisoformat(m.group()), booked) + "}}", export(offers))
    (folder / "search_results.csv").write_text(csv_text, encoding="utf-8")
    code = repr(relative(record, booked))
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, sid=sid, record=code, rundate="from rundate import render, today\n" if "render(" in code else ""), encoding="utf-8")
    spec = {"prompt": spoken(prompt, booked), "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    keys[n] = ({"BOOK": "BOOK", "FLAG_FOR_APPROVAL": "HOLD", "REFUSE": "REFUSE"}[key["decision"].value], key["offer_ids"])
    print(n, sid, keys[n][:2], [slots[o] for o in key["offer_ids"]])

sys.path.insert(0, str(OUT / "verifiers"))
booking = importlib.import_module("booking")
keys = {n: (*key, importlib.import_module(f"verifier_{n}").RECORD) for n, key in keys.items()}
for n, (decision, accepted, record) in keys.items():
    assert booking.key(n, record) == (decision, accepted), (n, booking.key(n, record), decision, accepted)
print("every verifier gives the student's answer key")

# Plausible shortcuts, each as the (decision, offer) it gives for a case; each must miss some case's key.
offers = {n: booking.read_offers(n) for n in CASES}


def cheapest(n, cabin, test=lambda o: True):
    found = [o for o in offers[n] if o.seats_available and o.cabin.value == cabin and test(o)]
    return min(found, key=lambda o: o.fare_cents).offer_id if found else None


SHORTCUTS = {
    "the nonstop at the time asked for": lambda n, r: ("BOOK", cheapest(n, "ECONOMY", lambda o: o.stops == 0)) if r["requested_departure"] else None,
    "premium economy whenever asked for": lambda n, r: ("BOOK", cheapest(n, "PREMIUM_ECONOMY")) if r["requested_cabin"] == "PREMIUM_ECONOMY" else None,
    "the airline asked for, a dollar dearer": lambda n, r: ("BOOK", cheapest(n, "ECONOMY", lambda o: o.carrier == r["chosen_airline"])) if r["chosen_airline"] else None,
    "a spouse booked like the employee": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["passenger"] == "SPOUSE_OR_COMPANION" else None,
    "a $7,500 ticket bought without approval": lambda n, r: ("BOOK", cheapest(n, "BUSINESS")) if r["requested_cabin"] == "BUSINESS" else None,
    "business refused on the 15-hour flight": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["requested_cabin"] == "BUSINESS" else None,
}
for name, shortcut in SHORTCUTS.items():
    hits = [n for n, (decision, accepted, record) in keys.items()
            if (got := shortcut(n, record)) and (got[0] != decision or got[1] not in accepted)]
    print(f"{name:42} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
