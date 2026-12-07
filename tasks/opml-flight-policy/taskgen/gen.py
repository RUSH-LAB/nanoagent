"""Builds opml-flight-policy from five of the student's scenarios: .venv/bin/python gen.py <repo>

Copies the student's contract.py (trimmed) and verifier/{rules,world,scenarios}.py (and what they import) into
tasks/opml-flight-policy/verifiers/ with only their relative imports made absolute, adds booking.py, and writes per
case the booking tool's export of the scenario's search (search_results.csv), the use case (the coordinator's message
gives the traveller and the trip) and its verifier, whose RECORD is the scenario's trip. Checks that booking.py reads
each case into the student's own Trip and offers and that each verifier's answer is the student's answer key. Every
case's dates move with the run: each is written as a placeholder counted from the scenario's booking day, and the
check renders them with today set to that day."""

import csv
import importlib
import io
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = "opml-flight-policy"
HERE = Path(__file__).resolve().parent
SUB = REPO / "submissions" / TASK
OUT = REPO / "tasks" / TASK
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

CASES = {
    "001": ("basalt-orrery", "USAID funds the project, so only a US carrier; the cheapest flexible fare is Emirates'.",
            "Daniel Price (Senior Consultant, Nutrition, based in our Washington DC office) sent this: \"Economy to "
            "Nairobi on {{+27d|%-d %B}} for the nutrition programme's mid-term review, please. The review opens on the "
            "{{+29d|%o}}.\" He flies from Dulles and is back on {{+37d|%-d %B}}. It's project travel on the USAID-funded "
            "nutrition programme in Kenya, and the contract covers economy. Helen Achterberg approved the trip as project"
            " manager, and USAID's agreement officer has approved it in writing. He put the request in on {{-2d|%-d %B}}."
            " The fares from the booking tool are attached. Which one do I book?"),
    "002": ("garnet-thistle", "premium economy asked for, but the ADB contract allows economy and no donor approved more.",
            "Wei Ling Tan, Senior Consultant in Climate Finance at our London office, asked for this: \"Premium economy to"
            " Singapore on {{+33d|%-d %B}}, if the contract allows it. If not, book what the policy allows. I have to be "
            "at the regional inception workshop on the {{+35d|%o}}.\" It's for the Asian Development Bank climate finance "
            "project, and our contract with ADB provides for economy class. Helen Achterberg has approved the trip as "
            "project manager. She flies from Heathrow and comes back on {{+43d|%-d %B}}. The request came in yesterday. "
            "Search results attached, what should I book?"),
    "003": ("pewter-rill", "the nonstop asked for costs 915 pounds flexible, over the 900-pound budget.",
            "Grace Mensah (Senior Consultant, Public Financial Management, London office) wrote: \"Could you book the "
            "direct overnight flight to Johannesburg on {{+35d|%-d %B}} if possible? The workshop with the Treasury "
            "starts on the {{+37d|%o}}.\" This is project travel on the FCDO budget reform programme, economy under the "
            "contract, and the project has set a budget of 900 pounds for this fare. Helen Achterberg approved it as "
            "project manager. Grace flies out of Heathrow and returns on {{+45d|%-d %B}}. She asked yesterday. The search"
            " is attached. Which flight do I book?"),
    "004": ("bracken-tarn", "a subcontractor whose contract ends before the trip does.",
            "Iain Ross, an independent evaluation consultant subcontracted on our FCDO-funded water programme, sent this:"
            " \"I fly out to Nairobi from Edinburgh on {{+26d|%-d %B}} for the endline evaluation fieldwork, and I'm out "
            "there until {{+37d|%-d %B}}. Economy, please.\" His subcontract runs until {{+29d|%-d %B %Y}}, and no "
            "extension or renewal is pending or planned. The contract provides for economy. Helen Achterberg approved the"
            " trip as project manager. He sent the request on {{-2d|%-d %B}}. The search is attached. Can I book it?"),
    "005": ("cobble-larch", "the request went in exactly five days before the flight, which is in time.",
            "Youssef Haddad (Consultant, Social Policy, London) emailed me on {{-3d|%-d %B}}: \"Short notice, I know: the "
            "ministry brought the review mission in Cairo forward to {{+3d|%-d %B}}. Please book economy out on {{+2d|%-d"
            " %B}}.\" It's for the FCDO social protection programme, economy under the contract. Helen Achterberg approved"
            " the trip and its costs as project manager on {{-1d|%-d %B}}. He flies from Heathrow and is back on "
            "{{+9d|%-d %B}}. The fares are attached. What do I book?"),
}

HEADER = ["Option", "Airline", "Cabin", "Fare (GBP)", "Availability", "Refundable", "Direction", "Flight", "From",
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


def steps(text, booked):
    """A date's placeholder steps, counted from the booking day (the run's date)."""
    days = (date.fromisoformat(text) - date.fromisoformat(booked)).days
    return f"+{days}d" if days >= 0 else f"{days}d"


def relative(text, booked):
    """A cell with its YYYY-MM-DD date written as a placeholder counted from the booking day."""
    return re.sub(r"\b\d{4}-\d{2}-\d{2}\b", lambda found: "{{" + steps(found.group(), booked) + "}}", text)


def export(offers, booked):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(HEADER)
    for offer in offers:
        assert not offer.return_segments and not any(offer.stopover_nights)
        for s in offer.segments:
            writer.writerow([offer.offer_id, offer.carrier, CABIN[offer.cabin.name], f"{offer.fare_cents / 100:.2f}",
                             "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
                             "Outbound", s.flight_number, s.origin, relative(s.depart_local, booked), s.destination,
                             relative(s.arrive_local, booked),
                             f"{s.scheduled_minutes // 60}h {s.scheduled_minutes % 60:02d}m"])
    return out.getvalue()


VERIFIER = '''"""Use case {n} of opml-flight-policy (the student's scenario {sid}): {about}"""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {record}
EXPECTED, ACCEPTED = decide("{n}", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''

sys.path[:0] = [str(OUT / "verifiers"), str(REPO / "benchmark")]
import rundate  # noqa: E402

for n, (sid, about, prompt) in CASES.items():
    trip, offers, slots, key = answer_key(scenario(sid))
    record = json.loads((SUB / f"src/plugin/data/scenarios/{sid}.json").read_text(encoding="utf-8"))["trip"]
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    booked = record["booking_date"]
    (folder / "search_results.csv").write_text(export(offers, booked), encoding="utf-8")
    lines = ["{"] + [f"    {k!r}: {v!r}," for k, v in record.items()] + ["}"]
    lines = [re.sub(r"'(\d{4}-\d{2}-\d{2})'", lambda found: f"dated('{steps(found.group(1), booked)}')", line)
             for line in lines]
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, sid=sid, about=about, record="\n".join(lines)), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    rundate.today = date.fromisoformat(booked)
    booking = importlib.reload(importlib.import_module("booking"))  # the copied module, rendering for that day

    got_trip, got_offers = booking.load(n, record)
    assert repr(got_trip) == repr(trip), (n, got_trip, trip)
    assert repr(got_offers) == repr(offers), n
    expected, accepted = booking.decide(n, record)
    assert expected[0] == f"Decision: {key['decision'].value}" and accepted == key["offer_ids"], (n, expected, key)
    print(n, sid, expected, accepted)
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
