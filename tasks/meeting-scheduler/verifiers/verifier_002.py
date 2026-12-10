"""Use case 002 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [("Library", 3), ("Garden Room", 5), ("Main Hall", 10)]
MEETINGS = [
    ("Board prep", ["Walter", "Samuel", "Noor"], 1, 3, None),
    ("Grant report", ["Samuel", "Noor"], 1, 3, "Wednesday"),
    ("Volunteer training", ["Grace", "Samuel"], 1, 3, None),
    ("Donor call", ["Walter", "Samuel"], 1, 2, "Friday"),
    ("Newsletter", ["Deborah", "Irene", "Patrick"], 2, 7, None),
    ("Events sync", ["Deborah", "Grace", "Irene", "Patrick"], 1, 5, None),
    ("Finance review", ["Walter", "Grace", "Samuel", "Patrick"], 1, 4, None),
    ("Partner meeting", ["Grace", "Samuel", "Irene", "Patrick"], 1, 5, None),
    ("Staff 1:1s", ["Walter", "Irene"], 1, 5, "Tuesday"),
]
EXPECTED = expected("002", ROOMS, MEETINGS)


def check(run):
    return check_file("002", ROOMS, MEETINGS, run, EXPECTED)
