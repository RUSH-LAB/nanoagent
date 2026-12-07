"""Use case 005 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Oak', 4), ('Pine', 5), ('Elm', 8)]
MEETINGS = [
    ('Client kickoff', ['Cleo', 'Eve', 'Gia'], 1, 3, None),
    ('Code review', ['Ana', 'Ben', 'Gia'], 1, 3, None),
    ('Architecture', ['Ben', 'Eve'], 1, 3, 'Thursday'),
    ('Standup deep dive', ['Ben', 'Cleo', 'Dev'], 1, 3, None),
    ('QA triage', ['Ana', 'Dev'], 2, 3, None),
    ('Release planning', ['Eve', 'Finn'], 2, 3, None),
    ('Customer demo', ['Cleo', 'Dev'], 2, 2, 'Friday'),
    ('Ops review', ['Ana', 'Ben', 'Dev', 'Gia'], 2, 7, None),
]
EXPECTED = expected("005", ROOMS, MEETINGS)


def check(run):
    return check_file("005", ROOMS, MEETINGS, run, EXPECTED)
