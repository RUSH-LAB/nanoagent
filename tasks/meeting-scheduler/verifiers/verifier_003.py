"""Use case 003 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [("B204", 3), ("B210", 5), ("Seminar Room", 8)]
MEETINGS = [
    ("lab meeting", ["Yusuf", "Arjun"], 1, 3, None),
    ("journal club", ["Mei", "Lucia"], 2, 2, None),
    ("thesis committee", ["Ingrid", "Mei", "Lucia"], 1, 6, None),
    ("safety briefing", ["Chloe", "Tobias"], 1, 3, None),
    ("data review", ["Yusuf", "Arjun", "Tobias"], 1, 3, None),
    ("grant writing", ["Arjun", "Tobias"], 1, 3, None),
    ("seminar prep", ["Yusuf", "Chloe", "Ingrid", "Arjun"], 2, 5, None),
    ("equipment demo", ["Yusuf", "Arjun", "Tobias", "Lucia"], 1, 5, None),
    ("paper planning", ["Ingrid", "Arjun", "Mei", "Tobias"], 1, 4, None),
]
EXPECTED = expected("003", ROOMS, MEETINGS)


def check(run):
    return check_file("003", ROOMS, MEETINGS, run, EXPECTED)
