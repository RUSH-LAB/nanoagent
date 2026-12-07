"""Builds uiowa-flight-policy from five of the student's scenarios: .venv/bin/python gen.py <repo>

Copies the student's contract.py (trimmed) and verifier/{rules,world,scenarios}.py (and what they import) into
tasks/uiowa-flight-policy/verifiers/ with only their relative imports made absolute, adds booking.py, and writes per
case the booking tool's export of the scenario's search (search_results.csv), the use case (the coordinator's message
gives the traveller and the trip) and its verifier, whose RECORD is the scenario's trip. Checks that booking.py reads
each case into the student's own Trip and offers and that each verifier's answer is the student's answer key.

Every case's dates move with the run: the scenario's dates are stored counted from its booking date, which is the run's
date: placeholders in the CSV and the prompt ({{+42d}}, {{+42d|%B %o}}), dated("+42d") in the RECORD. The checks run
each case with the run's date set to the scenario's booking date, where the RECORD gives the scenario's own trip."""

import csv
import datetime
import importlib
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = "uiowa-flight-policy"
HERE = Path(__file__).resolve().parent
SUB = REPO / "submissions" / TASK
OUT = REPO / "tasks" / TASK
sys.path[:0] = [str(SUB / "src"), str(SUB), str(REPO / "benchmark")]
import rundate  # noqa: E402
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

CASES = {
    "001": ("iris-mortar", "business class signed off by the department chair, not the Travel department, so coach.",
            "Can you book a flight for Daniel Kim, a Professor of Physics here? Daniel needs to fly from O'Hare to Tokyo Narita on {{+42d|%B %o}} for the neutrino physics workshop, which runs {{+44d|%B %-d}} to {{+46d|%B %-d}}. Daniel wrote: \"Business class has been approved for this trip, so please book it. If business isn't allowed, book coach. I have to be at the workshop.\" Our department chair, Alan Wu, signed off on business class for the trip, and Dean Carla Ruiz approved the trip itself in workflow. The booking tool's results are attached. What should I book?"),
    "002": ("thyme-ledger", "the ticket goes to Los Angeles for a conference in Las Vegas: a personal leg.",
            "Sofia Mendes, Assistant Professor of Statistics, is going to the data science conference in Las Vegas, {{+47d|%B %-d}} to {{+49d|%B %-d}}. Sofia asked: \"I'd like to fly O'Hare to Los Angeles on {{+45d|%B %o}}, spend a couple of days with my sister, and drive over to Vegas. Please book the Los Angeles flight.\" Raj Patel, our chair, approved the trip in workflow. I've attached the flight options for the {{+45d|%o}}. Which one should I buy?"),
    "003": ("gorse-thimble", "Economy Plus costs a dollar more than the lowest coach fare: an additional cost, so coach.",
            "Priya Nair (Assistant Professor, Mechanical Engineering) is flying O'Hare to Phoenix on {{+44d|%B %o}} for the materials engineering conference that opens the next morning and runs through the {{+47d|%o}}. Priya's note: \"I'd love an Economy Plus seat if the policy allows it. Otherwise coach.\" The trip is approved in workflow by our chair, Raj Patel. The search results are attached. What do I book?"),
    "004": ("vellum-crest", "the dean approved their own trip; it waits for the Vice-President's approval.",
            "Dean Robert Ashford of the College of Pharmacy needs O'Hare to Reagan National on {{+50d|%B %o}} for the pharmacy deans' annual meeting in Washington, {{+51d|%B %-d}} to {{+52d|%B %-d}}. The dean told me: \"I approved the trip in ProTrav myself, so go ahead and book coach.\" We've also sent it to Vice-President Kevin Lund for approval, but there's no answer yet. The fares are attached. Can I book it?"),
    "005": ("kelp-orrery", "the cheapest coach fare lands at 12:05, after the noon deadline; the next cheapest lands in time.",
            "Booking for Grace Liu, Associate Professor of Public Health, flying O'Hare to Boston on {{+41d|%B %o}} to present at the afternoon session of the New England public health forum ({{+41d|%B %-d}} to {{+42d|%B %-d}}). In Grace's words: \"I'm presenting at the 1:30 pm session of the public health forum that day, so I need to land by noon.\" Our chair Raj Patel approved the trip in workflow. The options from the booking tool are attached. Which flight should I book?"),
}

HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}

# The solver: the student's verifier modules, relative imports made absolute.
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
todo, done = ["rules", "world", "scenarios"], set()
while todo:
    name = todo.pop()
    if name in done:
        continue
    done.add(name)
    text = (SUB / "verifier" / f"{name}.py").read_text(encoding="utf-8")
    todo += re.findall(r"^from \.(\w+) import", text, re.M) + re.findall(r"^from \. import (\w+)", text, re.M)
    text = re.sub(r"^from \. import (\w+)", r"import \1", text, flags=re.M)
    text = re.sub(r"^from \.(\w+) import", r"from \1 import", text, flags=re.M)
    (OUT / "verifiers" / f"{name}.py").write_text(text, encoding="utf-8")
shutil.copy(HERE / "booking.py", OUT / "verifiers" / "booking.py")
used = sorted({name.strip() for module in [*done, "booking"] for line in re.findall(
    r"^from contract import (\([^)]*\)|.+)$", (OUT / "verifiers" / f"{module}.py").read_text(encoding="utf-8"), re.M)
    for name in line.strip("()").split(",") if name.strip()})
subprocess.run([sys.executable, str(HERE.parents[2] / "benchmark/taskgen/handbook-template/trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers" / "contract.py"), *used], check=True)


def export(offers):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(HEADER)
    for offer in offers:
        assert not offer.return_segments and not any(offer.stopover_nights)
        for s in offer.segments:
            writer.writerow([offer.offer_id, offer.carrier, CABIN[offer.cabin.name], f"{offer.fare_cents / 100:.2f}",
                             "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
                             "Outbound", s.flight_number, s.origin, s.depart_local, s.destination, s.arrive_local,
                             f"{s.scheduled_minutes // 60}h {s.scheduled_minutes % 60:02d}m"])
    return out.getvalue()


VERIFIER = '''"""Use case {n} of uiowa-flight-policy (the student's scenario {sid}): {about}"""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {record}
EXPECTED, ACCEPTED = decide("{n}", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''



def code(value, booked):
    """A RECORD value as Python: a date, a date and time, or two dates joined by " to ", counted from the booking date."""
    def dated(text):
        return f'dated("{(datetime.date.fromisoformat(text) - booked).days:+d}d")'
    if isinstance(value, str) and (m := re.fullmatch(r"(\d{4}-\d\d-\d\d)(?:( \d\d:\d\d)| to (\d{4}-\d\d-\d\d))?", value)):
        first, clock, last = m.groups()
        return dated(first) + (f' + "{clock}"' if clock else "") + (f' + " to " + {dated(last)}' if last else "")
    return repr(value)


sys.path.insert(0, str(OUT / "verifiers"))
for n, (sid, about, prompt) in CASES.items():
    trip, offers, slots, key = answer_key(scenario(sid))
    record = json.loads((SUB / f"src/plugin/data/scenarios/{sid}.json").read_text(encoding="utf-8"))["trip"]
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    booked = datetime.date.fromisoformat(record["booking_date"])
    relative = re.sub(r"\d{4}-\d\d-\d\d", lambda m: "{{%+dd}}" % (datetime.date.fromisoformat(m.group()) - booked).days, export(offers))
    (folder / "search_results.csv").write_text(relative, encoding="utf-8")
    lines = ["{"] + [f"    {k!r}: {code(v, booked)}," for k, v in record.items()] + ["}"]
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, sid=sid, about=about, record="\n".join(lines)), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    rundate.today = booked
    booking = importlib.reload(importlib.import_module("booking"))  # the copied module, on the scenario's booking date
    assert importlib.import_module(f"verifier_{n}").RECORD == record, n
    got_trip, got_offers = booking.load(n, record)
    assert repr(got_trip) == repr(trip), (n, got_trip, trip)
    assert repr(got_offers) == repr(offers), n
    expected, accepted = booking.decide(n, record)
    assert expected[0] == f"Decision: {key['decision'].value}" and accepted == key["offer_ids"], (n, expected, key)
    print(n, sid, expected, accepted)
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
