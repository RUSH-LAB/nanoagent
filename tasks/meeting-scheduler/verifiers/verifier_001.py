"""Use case 001 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Oak', 4), ('Pine', 6), ('Elm', 10)]
MEETINGS = [
    ('sprint planning', ['Ana', 'Cleo', 'Dev', 'Eve'], 1, 4, None),
    ('Design review', ['Cleo', 'Eve', 'Gia'], 2, 6, None),
    ('Budget check-in', ['Cleo', 'Eve'], 1, 3, 'Friday'),
    ('Hiring sync', ['Finn', 'Gia'], 1, 3, None),
    ('Vendor call', ['Eve', 'Finn'], 1, 3, None),
    ('Roadmap', ['Ana', 'Eve'], 2, 3, 'Monday'),
    ('Retro', ['Ben', 'Cleo', 'Dev', 'Finn'], 1, 5, None),
    ('Onboarding', ['Dev', 'Eve', 'Finn'], 2, 3, 'Monday'),
]
EXPECTED = expected("001", ROOMS, MEETINGS)


def check(run):
    return check_file("001", ROOMS, MEETINGS, run, EXPECTED)
