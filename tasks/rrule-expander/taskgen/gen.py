"""Builds tasks/rrule-expander. Run from the worktree: python3 gen.py

Each case is a calendar invite (.ics) of a daily recurring event with floating local times, and a span of dates the
message asks about. The student's verifier/__init__.py, its parsing and _expand copied unchanged as rrule_rules.py, gives every answer. Then checks every plausible mistake changes some case's answer, as a run today gives the cases: all
but 005 (its year said) move with the run, their dates placeholders counted from the run's date."""

import importlib
import json
import shutil
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/rrule-expander"
OUT = Path.cwd() / "tasks/rrule-expander"
# file, event summary, DTSTAMP, DTSTART, RRULE, first and last day asked about, prompt, and what the verifier says.
# A case whose dates move with the run (all but 005, whose year is said) writes them as placeholders: DTSTAMP, DTSTART
# and UNTIL as {{STEPS|%Y%m%d}}, the days asked about as STEPS.
CASES = {
    "001": ("pottery.ics", "Wheel throwing for beginners", "{{-7d|%Y%m%d}}T120000Z", "{{+2m+4d|%Y%m%d}}T183000",
            "FREQ=DAILY;INTERVAL=2;COUNT=6", "+2m+7d", "+3m-1d",
            "My pottery course invite is attached. I'm away until the {{+2m+7d|%o}} of {{+2m|%B}}, so which of the "
            "sessions can I still make between {{+2m+7d|%B %o}} and the end of the month?",
            "Wheel throwing for beginners, from the 5th of the month after next; the days asked about run from its 8th to its end"),
    "002": ("reminder.ics", "Take antibiotics", "{{-5d|%Y%m%d}}T120000Z", "{{-4d|%Y%m%d}}T080000",
            "FREQ=DAILY;UNTIL={{+7d|%Y%m%d}}T080000", "+3d", "+7d",
            "This is the reminder my doctor's office sent for my antibiotics. Which reminders will go off between "
            "{{+3d|%B %-d}} and {{+7d|%B %-d}}?",
            "Take antibiotics, daily until a week from today; the days asked about end on the UNTIL day"),
    "003": ("watering.ics", "Water the ferns", "{{+2m+3d-80d|%Y%m%d}}T120000Z", "{{+2m+3d-76d|%Y%m%d}}T194500",
            "FREQ=DAILY;INTERVAL=4", "+2m", "+3m-1d",
            "I set up a repeating watering reminder for my ferns, file attached. When will it remind me in {{+2m|%B}}?",
            "Water the ferns, every four days from the 4th of the month after next, minus 76 days"),
    "004": ("bootcamp.ics", "Morning bootcamp", "{{-7d|%Y%m%d}}T120000Z", "{{+14d>mon-7d|%Y%m%d}}T063000",
            "FREQ=DAILY;COUNT=5", "+14d>mon", "+14d>mon+6d",
            "Is there any bootcamp session the week of {{+14d>mon|%B %-d}} to {{+14d>mon+6d|%B %-d}}? The invite is attached.",
            "Morning bootcamp, five days from the Monday the week before the week asked about"),
    "005": ("pool.ics", "Shock the pool", "20251201T120000Z", "20280209T100000", "FREQ=DAILY;INTERVAL=10",
            "20280201", "20280331",
            "Can you list the dates my pool shock reminder comes up in February and March 2028? Here's the calendar "
            "entry.", "Shock the pool"),
}
INVITE = """BEGIN:VCALENDAR\r
VERSION:2.0\r
PRODID:-//Calendar//EN\r
BEGIN:VEVENT\r
UID:{uid}@calendar\r
DTSTAMP:{stamp}\r
SUMMARY:{summary}\r
DTSTART:{start}\r
DURATION:PT1H\r
RRULE:{rule}\r
END:VEVENT\r
END:VCALENDAR\r
"""
VERIFIER = '''"""Use case {n} of rrule-expander: {what}."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("{n}", "{file}", "{first}", "{last}")


def check(run):
    return check_answer(run, EXPECTED)
'''
RELATIVE = '''"""Use case {n} of rrule-expander: {what}."""

from occurrences import check as check_answer
from occurrences import solve
from rundate import day, render, today

# The days the message asks about, both whole, as the run's date gives them.
EXPECTED = solve("{n}", "{file}", day("{first}", today).strftime("%Y%m%d"), day("{last}", today).strftime("%Y%m%d"), lambda text: render(text, today))


def check(run):
    return check_answer(run, EXPECTED)
'''
TODAY = date.today()


def relative(n):
    return n != "005"


def rendered(n):
    """The case's DTSTART, RRULE and first and last day asked about as a run today gives them."""
    _, _, _, start, rule, first, last, _, _ = CASES[n]
    if not relative(n):
        return start, rule, first, last
    return (render(start, TODAY), render(rule, TODAY), day(first, TODAY).strftime("%Y%m%d"), day(last, TODAY).strftime("%Y%m%d"))


shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
text = (SUB / "verifier/__init__.py").read_text(encoding="utf-8")
head, cut = "from contract import TASKS, Tool\n", text.index("\ndef _required_fields(")
assert text.startswith(head)
(OUT / "verifiers/rrule_rules.py").write_text(
    '"""The student\'s verifier/__init__.py up to its _expand, unchanged; the tool checks after it, which use the\n'
    'contract, are left out."""\n# ruff: noqa: E702\n' + text[len(head):cut].rstrip() + "\n", encoding="utf-8")
shutil.copy(HERE / "occurrences.py", OUT / "verifiers/occurrences.py")
sys.path[:0] = [str(OUT / "verifiers"), str(Path.cwd() / "benchmark")]
import rundate  # noqa: E402

rundate.today = TODAY
from rundate import day, render  # noqa: E402
for n, (file, summary, stamp, start, rule, first, last, prompt, what) in CASES.items():
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    (folder / file).write_bytes(INVITE.format(uid=f"{n}-{file}", stamp=stamp, summary=summary, start=start, rule=rule).encode())
    (OUT / f"verifiers/verifier_{n}.py").write_text((RELATIVE if relative(n) else VERIFIER).format(
        n=n, what=what, file=file, first=first, last=last), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", **({"dates": "relative"} if relative(n) else {}),
            "files": {file: f"use-cases/files/{n}/{file}"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)


# The plausible mistakes; each must change some case's answer.
def wrong(n, count_from_window=False, until_exclusive=False, no_leap_day=False, last_day_excluded=False):
    start, rule, first, last = rendered(n)
    parts = dict(p.split("=") for p in rule.split(";"))
    step, count = int(parts.get("INTERVAL", 1)), int(parts["COUNT"]) if "COUNT" in parts else None
    until = datetime.strptime(parts["UNTIL"], "%Y%m%dT%H%M%S") if "UNTIL" in parts else None
    low = datetime.strptime(first, "%Y%m%d")
    high = datetime.strptime(last, "%Y%m%d") + (timedelta(0) if last_day_excluded else timedelta(hours=23, minutes=59,
                                                                                                   seconds=59))
    current, made, found = datetime.strptime(start, "%Y%m%dT%H%M%S"), 0, []
    while current <= high:
        if until and (current >= until if until_exclusive else current > until):
            break
        if count is not None and (len(found) if count_from_window else made) >= count:
            break
        made += 1
        if current >= low:
            found.append(current.strftime("%Y-%m-%d %H:%M"))
        current += timedelta(days=step)
        if no_leap_day and current.month == 2 and current.day == 29:
            current += timedelta(days=1)
    return found or ["none"]


MISTAKES = {"COUNT counted from the first day asked about": {"count_from_window": True},
            "UNTIL taken as exclusive": {"until_exclusive": True}, "no February 29th": {"no_leap_day": True},
            "the last day asked about left out": {"last_day_excluded": True}}
for n in CASES:
    assert wrong(n) == importlib.import_module(f"verifier_{n}").EXPECTED, n
for mistake, change in MISTAKES.items():
    caught = [n for n in CASES if wrong(n, **change) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
