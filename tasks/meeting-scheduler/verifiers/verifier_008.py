"""Use case 008 of meeting-scheduler: any schedule holding the most meetings is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [("Staff Room", 6), ("Op 3", 3)]
MEETINGS = [
    ("Infection control refresher", ["Okafor", "Lindqvist", "Paloma", "Brennan"], 1, 5, None),
    ("New scanner training", ["Okafor", "Brennan"], 2, 3, None),
    ("Rota planning", ["Paloma", "Lindqvist"], 1, 2, "Monday"),
    ("Case review", ["Okafor", "Lindqvist"], 1, 2, None),
    ("Supplier meeting", ["Paloma", "Brennan"], 1, 3, "Thursday"),
    ("Recall list cleanup", ["Lindqvist", "Paloma"], 1, 2, None),
]
EXPECTED = expected("008", ROOMS, MEETINGS)


def check(run):
    return check_file("008", ROOMS, MEETINGS, run, EXPECTED)
