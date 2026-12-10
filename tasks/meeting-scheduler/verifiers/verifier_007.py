"""Use case 007 of meeting-scheduler: any schedule holding the most meetings is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [("Community Room", 10), ("Office 2", 4), ("Kitchen Table", 6)]
MEETINGS = [
    ("Town hall", ["Grace", "Hector", "Imani", "Joel", "Kim"], 2, 14, None),
    ("Budget review", ["Grace", "Joel"], 1, 2, None),
    ("Gala planning", ["Imani", "Kim", "Grace"], 2, 5, None),
    ("Volunteer schedule", ["Hector", "Kim"], 1, 3, "Wednesday"),
    ("Website refresh", ["Joel", "Imani"], 1, 2, None),
    ("Board packet", ["Grace", "Hector", "Imani"], 1, 4, "Friday"),
]
EXPECTED = expected("007", ROOMS, MEETINGS)


def check(run):
    return check_file("007", ROOMS, MEETINGS, run, EXPECTED)
