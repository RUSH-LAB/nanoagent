"""Use case 005 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Snug', 4), ('Studio', 5), ('Boardroom', 8)]
MEETINGS = [
    ('Client kickoff', ['Nadia', 'Ruth', 'Ines'], 1, 3, None),
    ('Code review', ['Zoe', 'Felix', 'Ines'], 1, 3, None),
    ('Architecture', ['Felix', 'Ruth'], 1, 3, 'Thursday'),
    ('Standup deep dive', ['Felix', 'Nadia', 'Omar'], 1, 3, None),
    ('QA triage', ['Zoe', 'Omar'], 2, 3, None),
    ('Release planning', ['Ruth', 'Callum'], 2, 3, None),
    ('Customer demo', ['Nadia', 'Omar'], 2, 2, 'Friday'),
    ('Ops review', ['Zoe', 'Felix', 'Omar', 'Ines'], 2, 7, None),
]
EXPECTED = expected("005", ROOMS, MEETINGS)


def check(run):
    return check_file("005", ROOMS, MEETINGS, run, EXPECTED)
