"""Use case 010 of meeting-scheduler: any schedule holding the most meetings is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [("Fishtank", 4), ("Big Table", 8)]
MEETINGS = [
    ("Onboarding workshop", ["Jules", "Mateo", "Wren"], 3, 3, None),
    ("Customer demo", ["Sofia", "Tariq", "Jules"], 1, 3, "Friday"),
    ("Roadmap", ["Sofia", "Mateo", "Wren", "Tariq"], 2, 4, None),
    ("Pricing", ["Sofia", "Tariq"], 1, 2, None),
    ("Design handoff", ["Wren", "Mateo", "Jules"], 1, 3, None),
    ("All hands", ["Sofia", "Mateo", "Wren", "Tariq", "Jules"], 1, 5, None),
    ("Hiring debrief", ["Sofia", "Mateo"], 1, 2, "Wednesday"),
]
EXPECTED = expected("010", ROOMS, MEETINGS)


def check(run):
    return check_file("010", ROOMS, MEETINGS, run, EXPECTED)
