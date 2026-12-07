"""Use case 002 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Oak', 3), ('Pine', 5), ('Elm', 10)]
MEETINGS = [
    ('Board prep', ['Ben', 'Dev', 'Gia'], 1, 3, None),
    ('Grant report', ['Dev', 'Gia'], 1, 3, 'Wednesday'),
    ('Volunteer training', ['Cleo', 'Dev'], 1, 3, None),
    ('Donor call', ['Ben', 'Dev'], 1, 2, 'Friday'),
    ('Newsletter', ['Ana', 'Eve', 'Finn'], 2, 7, None),
    ('Events sync', ['Ana', 'Cleo', 'Eve', 'Finn'], 1, 5, None),
    ('Finance review', ['Ben', 'Cleo', 'Dev', 'Finn'], 1, 4, None),
    ('Partner meeting', ['Cleo', 'Dev', 'Eve', 'Finn'], 1, 5, None),
    ('Staff 1:1s', ['Ben', 'Eve'], 1, 5, 'Tuesday'),
]
EXPECTED = expected("002", ROOMS, MEETINGS)


def check(run):
    return check_file("002", ROOMS, MEETINGS, run, EXPECTED)
