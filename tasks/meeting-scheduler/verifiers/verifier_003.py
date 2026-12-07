"""Use case 003 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Oak', 3), ('Pine', 5), ('Elm', 8)]
MEETINGS = [
    ('Lab meeting', ['Ana', 'Dev'], 1, 3, None),
    ('Journal club', ['Eve', 'Gia'], 2, 2, None),
    ('Thesis committee', ['Cleo', 'Eve', 'Gia'], 1, 6, None),
    ('Safety briefing', ['Ben', 'Finn'], 1, 3, None),
    ('Data review', ['Ana', 'Dev', 'Finn'], 1, 3, None),
    ('Grant writing', ['Dev', 'Finn'], 1, 3, None),
    ('Seminar prep', ['Ana', 'Ben', 'Cleo', 'Dev'], 2, 5, None),
    ('Equipment demo', ['Ana', 'Dev', 'Finn', 'Gia'], 1, 5, None),
    ('Paper planning', ['Cleo', 'Dev', 'Eve', 'Finn'], 1, 4, None),
]
EXPECTED = expected("003", ROOMS, MEETINGS)


def check(run):
    return check_file("003", ROOMS, MEETINGS, run, EXPECTED)
