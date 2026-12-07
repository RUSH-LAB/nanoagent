"""UPDATE 10 for meeting-scheduler: each person's busy blocks (busy.csv) become their calendar export <name>.ics for
the week of Monday December 7, 2026, and the rooms and meetings (rooms.csv, meetings.csv), which the person says in
the message, move into the verifiers. Prints the old EXPECTED to compare. Run from the repo root."""

import csv
import importlib
import sys
from pathlib import Path

TASK = Path("tasks/meeting-scheduler")
DATE = {"Monday": "20261207", "Tuesday": "20261208", "Wednesday": "20261209", "Thursday": "20261210",
        "Friday": "20261211"}
WHAT = ["Busy", "Focus time", "Out of office", "Client call", "Dentist", "Training", "Lunch", "Travel"]


def rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


sys.path.insert(0, str(TASK / "verifiers"))
for case in ["001", "002", "003", "004", "005"]:
    folder = TASK / "use-cases/files" / case
    old = importlib.import_module(f"verifier_{case}").EXPECTED
    rooms = [(row["room"], int(row["seats"])) for row in rows(folder / "rooms.csv")]
    meetings = [(row["meeting"], row["attendees"].split("; "), int(row["hours"]), int(row["min_seats"]),
                 row["day"] or None) for row in rows(folder / "meetings.csv")]
    people = sorted({person for _, attendees, *_ in meetings for person in attendees})
    busy = rows(folder / "busy.csv")
    for person in people:
        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//Calendar export//{person}//EN", "CALSCALE:GREGORIAN"]
        for number, row in enumerate(r for r in busy if r["person"] == person):
            start, end = (int(row[key].split(":")[0]) for key in ("from", "to"))
            lines += ["BEGIN:VEVENT", f"UID:{person.lower()}-{case}-{number}@calendar",
                      f"DTSTART:{DATE[row['day']]}T{start:02d}0000", f"DTEND:{DATE[row['day']]}T{end:02d}0000",
                      f"SUMMARY:{WHAT[(number + len(person)) % len(WHAT)]}", "END:VEVENT"]
        lines.append("END:VCALENDAR")
        (folder / f"{person.lower()}.ics").write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    for name in ("busy.csv", "meetings.csv", "rooms.csv"):
        (folder / name).unlink()
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the '
        f'most is right."""\n\nfrom schedule import check_file, expected\n\n'
        f"# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message "
        f"gives them.\nROOMS = {rooms!r}\nMEETINGS = [\n" + "".join(f"    {m!r},\n" for m in meetings) + "]\n"
        f'EXPECTED = expected("{case}", ROOMS, MEETINGS)\n\n\ndef check(run):\n'
        f'    return check_file("{case}", ROOMS, MEETINGS, run, EXPECTED)\n', encoding="utf-8")
    (Path(__file__).resolve().parent / f"old_expected_{case}.txt").write_text(
        old["schedule.csv"], encoding="utf-8")
    print(case, rooms, people)
    for m in meetings:
        print("   ", m)
