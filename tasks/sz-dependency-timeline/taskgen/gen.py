"""Builds tasks/sz-dependency-timeline. Run from the worktree: python3 gen.py

Each case is a person describing a plan's steps in words, each with how long it takes and what it has to wait for, and
asking when some steps can start and finish and how long the whole plan takes. The student's verifier/operation.py,
copied with its import made plain, schedules every case (earliest start, as many hands as needed). Traps: a step with
nothing to wait for mentioned late, zero-length steps, a long independent step that sets the total, steps told before
the steps they wait for, and a redundant wait. Then checks every plausible mistake changes some case's answer."""

import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/sz-dependency-timeline"
OUT = Path.cwd() / "tasks/sz-dependency-timeline"

# case -> (title, steps in the order the message tells them, the steps asked about in the order asked, prompt)
CASES = {
    "001": ("kitchen remodel", [
        ("Demo", 3, []),
        ("Plumbing rough-in", 2, ["Demo"]),
        ("Electrical rough-in", 3, ["Demo"]),
        ("Inspection", 1, ["Plumbing rough-in", "Electrical rough-in"]),
        ("Drywall", 4, ["Inspection"]),
        ("Cabinets", 2, ["Drywall"]),
        ("Countertop templating", 1, ["Cabinets"]),
        ("Countertop fabrication", 8, ["Countertop templating"]),
        ("Countertop install", 1, ["Countertop fabrication"]),
        ("Appliance delivery", 25, []),
        ("Appliance install", 1, ["Countertop install", "Appliance delivery"]),
    ], ["Drywall", "Appliance install"],
        "We're redoing our kitchen and I'm trying to get a handle on the calendar. Demo starts today and takes 3 days. "
        "After demo, the plumbing rough-in takes 2 days and the electrical rough-in takes 3, and different crews can do "
        "them at the same time. The inspection takes a day once both rough-ins are done. Then drywall, 4 days, then "
        "cabinets, 2 days. Once the cabinets are in, the countertop people come and template, which is a day, then "
        "fabrication takes 8 days and the install is one more day. Oh, and we ordered the appliances today and the store "
        "says delivery takes 25 days. Installing them is a day, after the countertops are in and the appliances have "
        "arrived. Counting today as day 0, when does the drywall start and finish, when do the appliances go in, and how "
        "many days until the whole kitchen is done?"),
    "002": ("CI pipeline", [
        ("Checkout", 1, []),
        ("Install dependencies", 4, ["Checkout"]),
        ("Lint", 2, ["Install dependencies"]),
        ("Type check", 3, ["Install dependencies"]),
        ("Unit tests", 6, ["Install dependencies"]),
        ("Build", 5, ["Install dependencies"]),
        ("Checks passed gate", 0, ["Lint", "Type check", "Unit tests"]),
        ("Integration tests", 8, ["Build", "Checks passed gate"]),
        ("Package", 2, ["Build"]),
        ("Deploy to staging", 3, ["Integration tests", "Package"]),
    ], ["Integration tests", "Deploy to staging"],
        "I'm sketching out our new CI pipeline and want to know how long a run will take if we give it as many runners "
        "as it wants. Checkout takes about a minute, then installing dependencies takes 4 minutes. After that, lint takes "
        "2 minutes, type checking 3, unit tests 6 and the build 5, all in parallel. There's a gate job that just waits "
        "for lint, type checking and unit tests to pass, and it takes no time itself. Integration tests take 8 minutes "
        "and need both the build and the gate. Packaging takes 2 minutes after the build. Deploying to staging takes 3 "
        "minutes once integration tests and packaging are both done. In minutes from the start of a run, when do the "
        "integration tests start and finish, when does the staging deploy start and finish, and how long is the whole "
        "run?"),
    "003": ("wedding planning", [
        ("Book the venue", 3, []),
        ("Design invitations", 2, ["Book the venue"]),
        ("Print invitations", 1, ["Design invitations"]),
        ("RSVP window", 6, ["Print invitations"]),
        ("Book the caterer", 2, ["Book the venue"]),
        ("Menu tasting", 1, ["Book the caterer"]),
        ("Final headcount", 1, ["RSVP window", "Menu tasting"]),
        ("Seating chart", 1, ["Final headcount"]),
        ("Dress", 16, []),
    ], ["Final headcount", "Seating chart"],
        "My partner and I are planning our wedding and trying to see the earliest it could realistically happen. Booking "
        "the venue will take about 3 weeks of back and forth. Once we have it, designing the invitations takes 2 weeks "
        "and printing them 1 week, and then we give people 6 weeks to RSVP. Also once the venue is booked, finding and "
        "booking a caterer takes 2 weeks, then the menu tasting is a week. The final headcount goes to the caterer after "
        "the RSVPs close and the tasting is done, and that takes a week, then the seating chart takes another week. My "
        "dress is made to order and the shop quoted 16 weeks, and I can order it right away. In weeks from now, when do "
        "we do the final headcount, when is the seating chart done, and how many weeks until everything's ready?"),
    "004": ("house move", [
        ("Movers", 1, ["Packing", "Cleaning"]),
        ("Boxes", 2, []),
        ("Packing", 5, ["Boxes"]),
        ("Keys", 7, []),
        ("Cleaning", 1, ["Keys"]),
        ("Internet install", 3, ["Keys"]),
        ("Unpacking", 4, ["Movers"]),
        ("Desk assembly", 1, ["Movers"]),
        ("Working from the new place", 0, ["Internet install", "Movers", "Desk assembly"]),
    ], ["Movers", "Working from the new place"],
        "Help me plan my move. The movers need a day, and they can only come once everything is packed and the new "
        "apartment has been cleaned. The boxes I ordered arrive in 2 days, and packing will take me 5 days once I have "
        "them. I get the keys in 7 days, and the cleaners need a day after that. The internet provider needs 3 days from "
        "when I have the keys. After the movers, unpacking takes 4 days, and putting my desk back together takes a day. "
        "I can start working from the new place as soon as the internet is in, the movers are done and the desk is "
        "assembled. In days from today, when do the movers start and finish, when can I first work from the new place, "
        "and how many days until I'm completely done?"),
    "005": ("dinner party", [
        ("Brine the chicken", 120, []),
        ("Preheat the oven", 20, []),
        ("Roast the chicken", 75, ["Brine the chicken", "Preheat the oven"]),
        ("Rest the chicken", 15, ["Roast the chicken"]),
        ("Carve", 5, ["Rest the chicken"]),
        ("Gravy", 10, ["Rest the chicken"]),
        ("Peel potatoes", 15, []),
        ("Boil potatoes", 25, ["Peel potatoes"]),
        ("Mash potatoes", 10, ["Boil potatoes"]),
        ("Set the table", 10, []),
        ("Serve", 0, ["Carve", "Gravy", "Mash potatoes", "Set the table"]),
    ], ["Roast the chicken", "Gravy", "Serve"],
        "Dinner party tonight and there are four of us in the kitchen, so anything that doesn't depend on something "
        "else can happen at once. The chicken brines for 120 minutes, and the oven takes 20 minutes to preheat. The "
        "roast is 75 minutes and needs the brined chicken and a hot oven. It rests 15 minutes, then carving takes 5, and "
        "the gravy from the drippings takes 10 after it has rested. Peeling the potatoes takes 15 minutes, boiling 25, "
        "mashing 10. Setting the table takes 10. We serve the moment the chicken's carved, the gravy and mash are done "
        "and the table's set. In minutes from when we start, when does the roast go in and come out, when is the gravy "
        "started and done, when do we serve, and how long is it all?"),
}
VERIFIER = '''"""Use case {n} of sz-dependency-timeline: {title}."""

from timeline import check as check_answer
from timeline import solve

STEPS = {steps}
ASKED = {asked!r}
EXPECTED = solve(STEPS, ASKED)


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
(OUT / "use-cases").mkdir(parents=True)
for name in ("checks.py", "operation.py"):
    text = (SUB / "verifier" / name).read_text(encoding="utf-8").replace("from .checks import", "from checks import")
    (OUT / "verifiers" / name).write_text(text, encoding="utf-8")
shutil.copy(HERE / "timeline.py", OUT / "verifiers/timeline.py")
sys.path.insert(0, str(OUT / "verifiers"))
for n, (title, steps, asked, prompt) in CASES.items():
    for bad in ";{}[]=|<>`":
        assert bad not in prompt, (n, bad)
    lines = ["["] + [f"    {step!r}," for step in steps] + ["]"]
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, title=title, steps="\n".join(lines), asked=asked), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py"}, indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)


# The plausible mistakes; each must change some case's answer. A rule gives a step's start from the steps, the step's
# index, and the finish of every step placed so far.
def latest(steps, i, finish):
    return max((finish[n] for n in steps[i][2]), default=0)


def told_before(steps, i, finish):
    return latest(steps, i, finish) if steps[i][2] or not i else finish.get(steps[i - 1][0], 0)


def answer(steps, asked, rule=latest, total_of=None):
    finish, times = {}, {}
    while len(times) < len(steps):
        for i, (name, duration, needs) in enumerate(steps):
            if name not in times and all(n in finish for n in needs):
                start = rule(steps, i, finish)
                times[name] = (start, start + duration)
                finish[name] = start + duration
    total = total_of(steps, times) if total_of else max(t[1] for t in times.values())
    return [f"{a}: start {times[a][0]}, finish {times[a][1]}" for a in asked] + [f"Total: {total}"]


MISTAKES = {
    "one step at a time": lambda steps, asked: answer(
        steps, asked, lambda st, i, f: max(f.values(), default=0)),
    "a step starts the unit after what it waits for": lambda steps, asked: answer(
        steps, asked, lambda st, i, f: max((f[n] + 1 for n in st[i][2]), default=0)),
    "the waits added up instead of the longest taken": lambda steps, asked: answer(
        steps, asked, lambda st, i, f: sum(f[n] for n in st[i][2])),
    "a step waits only for its prerequisites' own lengths": lambda steps, asked: answer(
        steps, asked, lambda st, i, f: max((d for name, d, _ in st if name in st[i][2]), default=0)),
    "a step with nothing to wait for starts after the one told before it": lambda steps, asked: answer(
        steps, asked, told_before),
    "a zero-length step counted as one unit": lambda steps, asked: answer(
        [(name, duration or 1, needs) for name, duration, needs in steps], asked),
    "the total is when the last-told step finishes": lambda steps, asked: answer(
        steps, asked, total_of=lambda st, times: times[st[-1][0]][1]),
}
for n, (title, steps, asked, prompt) in CASES.items():
    assert answer(steps, asked) == importlib.import_module(f"verifier_{n}").EXPECTED, n
for mistake, wrong in MISTAKES.items():
    caught = [n for n, (_, steps, asked, _) in CASES.items()
              if wrong(steps, asked) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
