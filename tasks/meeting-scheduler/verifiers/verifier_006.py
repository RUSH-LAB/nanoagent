"""Use case 006 of meeting-scheduler: any schedule holding the most meetings is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [("Loft", 6), ("Studio B", 3)]
MEETINGS = [
    ("Brand workshop", ["Ava", "Liam", "Noah", "Mia"], 2, 4, None),
    ("Client check-in", ["Ava", "Ella"], 1, 2, "Tuesday"),
    ("Portfolio review", ["Liam", "Ella", "Mia"], 1, 3, None),
    ("Copy edit", ["Noah", "Ella"], 1, 2, None),
    ("Pitch rehearsal", ["Ava", "Liam", "Noah", "Ella", "Mia"], 2, 5, "Thursday"),
    ("Invoice run", ["Mia"], 1, 1, "Friday"),
]
EXPECTED = expected("006", ROOMS, MEETINGS)


def check(run):
    return check_file("006", ROOMS, MEETINGS, run, EXPECTED)
