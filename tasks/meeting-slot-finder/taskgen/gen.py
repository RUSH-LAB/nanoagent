"""Writes meeting-slot-finder's five cases (each person's calendar export, .ics, as a calendar app writes it), the
verifiers, and checks that every plausible mistake changes some case: python3 gen.py <repo>"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/meeting-slot-finder"
sys.path.insert(0, str(TASK / "verifiers"))
import calendars  # noqa: E402

MON = date(2027, 1, 11)


def ev(day, start, end, summary, *, rrule=None, status=None, transp=None):
    return {"day": day, "start": start, "end": end, "summary": summary, "rrule": rrule, "status": status, "transp": transp}


# Each case: {person: events}, first day, last day, working day, minutes, prompt. day is days after MON.
CASES = {
    "001": ({"Alice": [ev(0, "09:00", "10:30", "Planning"), ev(0, "13:00", "14:00", "Lunch with vendor"),
                       ev(1, "09:00", "10:30", "Design review"), ev(2, "09:00", "11:00", "Workshop")],
             "Bob": [ev(0, "10:00", "11:00", "1:1"), ev(0, "14:00", "15:00", "Interview"), ev(0, "15:00", "17:00", "Offsite prep"),
                     ev(1, "13:00", "14:00", "Budget"), ev(2, "11:00", "12:00", "Customer call")],
             "Cara": [ev(0, "11:00", "12:00", "Standup"), ev(1, "15:00", "16:00", "Hiring sync"), ev(2, "10:00", "10:30", "Coffee")]},
            0, 2, "08:00", "18:00", 150,
            "I need a two and a half hour block with Alice, Bob and Cara sometime Monday to Wednesday next week "
            "(January 11 to 13), between 8am and 6pm. Their calendars are exported in the folder. What's the earliest "
            "time that works?"),
    "002": ({"Dana": [ev(0, "09:00", "10:00", "Team sync"), ev(0, "11:00", "12:00", "Review")],
             "Eli": [ev(0, "10:00", "10:15", "Check-in"), ev(0, "12:00", "13:00", "Lunch"), ev(0, "14:00", "17:00", "Training")]},
            0, 1, "09:00", "17:00", 45,
            "When's the first time Dana and Eli are both free for 45 minutes on Monday the 11th or Tuesday the 12th? "
            "Office hours are 9 to 5. Calendars attached."),
    "003": ({"Farah": [ev(0, "09:00", "09:30", "Daily standup", rrule="FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR"),
                       ev(0, "10:00", "12:00", "Roadmap", status="CANCELLED"), ev(0, "13:00", "17:00", "Quarterly review"),
                       ev(1, "11:00", "17:00", "Site visit")],
             "Gus": [ev(0, "09:00", "09:30", "Daily standup", rrule="FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR"),
                     ev(0, "12:00", "13:00", "Lunch"), ev(1, "09:30", "10:30", "Vendor demo")],
             "Hana": [ev(-7, "09:30", "10:00", "Ops weekly", rrule="FREQ=WEEKLY;BYDAY=MO"), ev(1, "10:30", "11:00", "Call")]},
            0, 4, "09:00", "17:00", 90,
            "Can you find the earliest 90 minute slot next week (Mon Jan 11 to Fri Jan 15, 9:00 to 17:00) where Farah, "
            "Gus and Hana are all free? I've exported their calendars from Outlook."),
    "004": ({"Ivan": [ev(2, "07:00", "10:00", "Gym", transp="TRANSPARENT"), ev(2, "10:00", "11:00", "Board prep"),
                      ev(2, "13:30", "15:00", "Customer onsite")],
             "June": [ev(2, "06:30", "09:30", "Flight"), ev(2, "11:30", "12:00", "Quick sync"),
                      ev(2, "15:00", "15:30", "Focus time", transp="TRANSPARENT")],
             "Kai": [ev(2, "12:00", "13:00", "Lunch"), ev(3, "08:30", "18:00", "Training day")]},
            2, 3, "08:30", "17:30", 120,
            "Ivan, June and Kai need two hours together on Wednesday or Thursday (January 13 or 14), sometime between "
            "8:30 and 5:30. Here are their calendar files. When's the earliest we can do it?"),
    "005": ({"Leo": [ev(0, "09:00", "12:00", "Audit"), ev(1, "12:30", "17:00", "Audit")],
             "Mia": [ev(0, "12:00", "17:00", "Conference"), ev(1, "09:00", "11:00", "Conference"),
                     ev(1, "11:00", "11:30", "Wrap-up")]},
            0, 1, "09:00", "17:00", 90,
            "is there any 90 minute window where Leo and Mia are both free on monday or tuesday (the 11th and 12th), "
            "9 to 5? calendars attached"),
}


def ics(name, events):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Example Corp//Calendar Export//EN", "CALSCALE:GREGORIAN",
             f"X-WR-CALNAME:{name}"]
    for number, e in enumerate(events, 1):
        d = MON + timedelta(e["day"])
        lines += ["BEGIN:VEVENT", f"UID:{name.lower()}-{number}@calendar.example.com", "DTSTAMP:20270104T120000Z",
                  f"DTSTART:{d:%Y%m%d}T{e['start'].replace(':', '')}00", f"DTEND:{d:%Y%m%d}T{e['end'].replace(':', '')}00",
                  f"SUMMARY:{e['summary']}"]
        lines += [f"RRULE:{e['rrule']}"] * bool(e["rrule"]) + [f"STATUS:{e['status']}"] * bool(e["status"])
        lines += [f"TRANSP:{e['transp']}"] * bool(e["transp"]) + ["END:VEVENT"]
    return "\r\n".join(lines + ["END:VCALENDAR"]) + "\r\n"


VERIFIER = '''"""Use case {n} of meeting-slot-finder."""

from datetime import date

from calendars import check_slot, earliest

# What the person asks: who, the dates, the working day, the meeting's length in minutes.
NAMES = {names!r}
FIRST, LAST = date({first.year}, {first.month}, {first.day}), date({last.year}, {last.month}, {last.day})
DAY_START, DAY_END, MINUTES = "{start}", "{end}", {minutes}
EXPECTED = earliest("{n}", NAMES, FIRST, LAST, DAY_START, DAY_END, MINUTES)


def check(run):
    return check_slot(run, EXPECTED)
'''

for n, (people, first, last, start, end, minutes, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    for name, events in people.items():
        (folder / f"{name}.ics").write_bytes(ics(name, events).encode())
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, names=list(people), first=MON + timedelta(first), last=MON + timedelta(last), start=start, end=end,
        minutes=minutes), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {f"{name}.ics": f"use-cases/files/{n}/{name}.ics" for name in people}}
    (TASK / "use-cases").mkdir(exist_ok=True)
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")


def m(t):
    return int(t[:2]) * 60 + int(t[3:])


def misread(people, first, last, start, end, minutes, *, closed=False, strict=False, cancelled=False, transparent=False,
            no_rrule=False, no_hours=False):
    for day in range(first, last + 1):
        busy = []
        for events in people.values():
            for e in events:
                if e["status"] == "CANCELLED" and not cancelled or e["transp"] and not transparent:
                    continue
                on = e["day"] == day or (e["rrule"] and not no_rrule and day >= e["day"]
                                          and ["MO", "TU", "WE", "TH", "FR"][day % 7] in e["rrule"].split("BYDAY=")[1])
                if on:
                    busy.append((m(e["start"]), m(e["end"]) + closed))
        lo, hi = (0, 1440) if no_hours else (m(start), m(end))
        t = lo
        while t + minutes <= hi:
            if all(t + minutes <= a or b <= t for a, b in busy) and not (strict and any(b == t or a == t + minutes for a, b in busy)):
                d = MON + timedelta(day)
                return [f"{d.isoformat()} {t // 60:02d}:{t % 60:02d}-{(t + minutes) // 60:02d}:{(t + minutes) % 60:02d}"]
            t += 1
    return [calendars.NONE]


MISTAKES = {"a meeting's end minute still busy": {"closed": True},
            "no meeting right after another": {"strict": True},
            "cancelled meetings counted": {"cancelled": True}, "events shown as free counted": {"transparent": True},
            "repeating events only on their first day": {"no_rrule": True},
            "outside working hours allowed": {"no_hours": True}}
bad = False
for n, c in CASES.items():
    expected = calendars.earliest(n, list(c[0]), MON + timedelta(c[1]), MON + timedelta(c[2]), c[3], c[4], c[5])
    assert expected == misread(*c[:6]), (n, expected, misread(*c[:6]))
    print(n, expected)
for mistake, kw in MISTAKES.items():
    changed = [n for n, c in CASES.items() if misread(*c[:6], **kw) != misread(*c[:6])]
    print(f"{mistake:42} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
