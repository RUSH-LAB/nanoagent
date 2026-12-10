"""Use case 009 of meeting-scheduler: any schedule holding the most meetings is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [("Room 314", 3), ("Reading Room", 5)]
MEETINGS = [
    ("Group meeting", ["Rania", "Tomas", "Beatriz", "Chen", "Dana"], 1, 5, None),
    ("Paper sync", ["Rania", "Tomas"], 1, 2, None),
    ("Microscope training", ["Dana", "Beatriz"], 2, 2, None),
    ("Grant planning", ["Chen", "Rania", "Beatriz"], 2, 3, None),
    ("Code review", ["Tomas", "Dana"], 1, 2, None),
    ("Thesis check-in", ["Chen", "Beatriz"], 1, 2, None),
    ("Safety walk-through", ["Chen", "Dana", "Tomas"], 1, 3, None),
    ("Reading list", ["Beatriz", "Rania"], 1, 2, None),
]
EXPECTED = expected("009", ROOMS, MEETINGS)


def check(run):
    return check_file("009", ROOMS, MEETINGS, run, EXPECTED)
