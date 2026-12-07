"""Use case 001 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Fishbowl', 4), ('Atlas', 6), ('Big Room', 10)]
MEETINGS = [
    ('sprint planning', ['Priya', 'Marta', 'Kenji', 'Rachel'], 1, 4, None),
    ('Design review', ['Marta', 'Rachel', 'Hannah'], 2, 6, None),
    ('Budget check-in', ['Marta', 'Rachel'], 1, 3, 'Friday'),
    ('Hiring sync', ['Luis', 'Hannah'], 1, 3, None),
    ('Vendor call', ['Rachel', 'Luis'], 1, 3, None),
    ('Roadmap', ['Priya', 'Rachel'], 2, 3, 'Monday'),
    ('Retro', ['Tom', 'Marta', 'Kenji', 'Luis'], 1, 5, None),
    ('Onboarding', ['Kenji', 'Rachel', 'Luis'], 2, 3, 'Monday'),
]
EXPECTED = expected("001", ROOMS, MEETINGS)


def check(run):
    return check_file("001", ROOMS, MEETINGS, run, EXPECTED)
