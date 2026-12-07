"""Use case 003 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Oak', 3), ('Pine', 5), ('Elm', 8)]
MEETINGS = [
    ('lab meeting', ['Ana', 'Dev'], 1, 3, None),
    ('journal club', ['Eve', 'Gia'], 2, 2, None),
    ('thesis committee', ['Cleo', 'Eve', 'Gia'], 1, 6, None),
    ('safety briefing', ['Ben', 'Finn'], 1, 3, None),
    ('data review', ['Ana', 'Dev', 'Finn'], 1, 3, None),
    ('grant writing', ['Dev', 'Finn'], 1, 3, None),
    ('seminar prep', ['Ana', 'Ben', 'Cleo', 'Dev'], 2, 5, None),
    ('equipment demo', ['Ana', 'Dev', 'Finn', 'Gia'], 1, 5, None),
    ('paper planning', ['Cleo', 'Dev', 'Eve', 'Finn'], 1, 4, None),
]
EXPECTED = expected("003", ROOMS, MEETINGS)


def check(run):
    return check_file("003", ROOMS, MEETINGS, run, EXPECTED)
