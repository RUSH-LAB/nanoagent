"""Build oas-flight-policy: the student's rules, world and scenarios modules copied into verifiers/ (relative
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
TASK = "oas-flight-policy"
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
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]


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
        for direction, segments in (("Outbound", offer.segments), ("Return", offer.return_segments)):
            for s in segments:
                writer.writerow([offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents // 100}.{offer.fare_cents % 100:02d}",
                                 "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
                                 direction, s.flight_number, s.origin, s.depart_local, s.destination, s.arrive_local,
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
    "001": ("condor-flats", "Gabriel Monteiro, Director of the Department of Economic Development, is flying Dulles to Sao Paulo on Monday, April 12, overnight, for the trade-facilitation workshop that starts at 2 pm the next day. His travel request was approved by Secretary Kim Osei-Barrow on February 19. He wrote: \"I'd like business class for the overnight flight if the policy allows it, and if not, book what it allows.\" There's no Premium Fare Authorization Form. The agency's search results are attached. Which one should I book?"),
    "002": ("guava-ledge", "Daniel Achterberg, Program Officer at CICTE, is going to the Inter-American cybersecurity forum in Los Angeles, flying from Dulles on Monday, March 15. The forum opens at 9 the next morning. Secretary Farah Mendoza-Lyle approved his travel request on January 20. He said he'd rather fly nonstop, if the policy lets him have it without any extra justification, and otherwise book what the policy calls for. Search results attached. What do I buy?"),
    "003": ("ocelot-spire", "Simone Adeyemi, Trade Policy Advisor in the Department of Economic Development, presents at the Pacific trade forum in Los Angeles at 9 am on Tuesday, May 4, and flies from Dulles the day before. Her director, Gabriel Monteiro, approved the travel request on March 10, and on March 12 the Secretary General approved her Premium Fare Authorization Form for business class on this trip (medical certificate on file). Her message: \"First class is only about $300 more on the United nonstop, so could you put me in first? If the form doesn't cover that, book what it does cover.\" The search is attached. What should I book?"),
    "004": ("urchin-bay", "Carlos Benitez, Senior Specialist in the Department of Effective Public Management, is going to Santiago for the Inter-American Development Bank's conference, and the IDB has already bought his round trip from Dulles, out March 1 and back March 6. We've asked him to present at our own public-management workshop in Santiago on March 5, while he's there, and his director Ruth Kagame-Silva approved the travel request on January 6. I ran a search for Dulles to Santiago on March 1 (attached). What should the OAS buy for him?"),
    "005": ("wren-caldera", "Oscar Mejia-Ruiz, Legal Officer in the Department of Legal Cooperation, flies Dulles to Sao Paulo overnight on Monday, September 13, for the anti-corruption follow-up meetings at 2 pm the next day. His director, Ines Albornoz, approved the travel request on July 19. Because of his back, his Premium Fare Authorization Form for business class on this trip (medical certificate on file) was signed on July 22 by the Chief of Staff, Mariano Ocampo. He's asked for business. Search results attached. What do I do?"),
}
VERIFIER = '''"""Use case {n} of oas-flight-policy: the student's scenario {sid}."""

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
    record["origin"], record["destination"] = record["origin"]["code"], record["destination"]["code"]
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


def cheapest(n, cabin=None, carrier=None):
    found = [o for o in offers[n] if o.seats_available and (cabin is None or o.cabin.value == cabin) and (carrier is None or o.carrier == carrier)]
    return min(found, key=lambda o: o.fare_cents).offer_id if found else None


def nonstop(n):
    return min((o for o in offers[n] if o.cabin.value == "ECONOMY" and len(o.segments) == 1), key=lambda o: o.fare_cents).offer_id


SHORTCUTS = {
    "business on a long overnight flight": lambda n, r: ("BOOK", cheapest(n, "BUSINESS")) if r["requested_cabin"] == "BUSINESS" else None,
    "the nonstop asked for": lambda n, r: ("BOOK", nonstop(n)) if r["requested_routing"] == "NONSTOP" else None,
    "the cabin asked for, form or not": lambda n, r: ("BOOK", cheapest(n, r["requested_cabin"])) if r["requested_cabin"] != "ECONOMY" else None,
    "a ticket bought though another body paid the trip": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["ticket_from_others"] else None,
    "economy whenever the form is not the Secretary General's": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["requested_cabin"] != "ECONOMY" and not any(s["role"] == "SECRETARY_GENERAL" for s in r["sign_offs"]) else None,
}
for name, shortcut in SHORTCUTS.items():
    hits = [n for n, (decision, accepted, record) in keys.items()
            if (got := shortcut(n, record)) and (got[0] != decision or got[1] not in accepted)]
    print(f"{name:46} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
