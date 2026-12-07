"""Use case 004 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Oak', 3), ('Pine', 5), ('Elm', 8)]
MEETINGS = [
    ('Menu tasting', ['Cleo', 'Finn'], 1, 2, None),
    ('Supplier call', ['Ana', 'Ben', 'Cleo'], 1, 4, None),
    ('Shift planning', ['Cleo', 'Dev', 'Eve', 'Finn'], 1, 5, None),
    ('Health inspection prep', ['Cleo', 'Eve', 'Gia'], 1, 3, None),
    ('Marketing sync', ['Ana', 'Dev', 'Eve', 'Finn'], 1, 5, 'Wednesday'),
    ('Catering review', ['Ben', 'Cleo', 'Dev', 'Eve'], 1, 4, 'Wednesday'),
    ('Inventory', ['Cleo', 'Dev', 'Gia'], 1, 7, None),
    ('Training', ['Ben', 'Gia'], 2, 2, None),
    ('Owners meeting', ['Dev', 'Gia'], 2, 6, None),
]
EXPECTED = expected("004", ROOMS, MEETINGS)


def check(run):
    return check_file("004", ROOMS, MEETINGS, run, EXPECTED)
