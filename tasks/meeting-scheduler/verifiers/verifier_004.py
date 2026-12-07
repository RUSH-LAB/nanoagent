"""Use case 004 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

# The rooms (name, seats) and meetings (title, attendees, hours, seats needed, day or None), as the message gives them.
ROOMS = [('Back Office', 3), ('Test Kitchen', 5), ('Private Dining Room', 8)]
MEETINGS = [
    ('menu tasting', ['Jamal', 'Aiko'], 1, 2, None),
    ('Supplier call', ['Marco', 'Sandra', 'Jamal'], 1, 4, None),
    ('Shift planning', ['Jamal', 'Rosa', 'Pete', 'Aiko'], 1, 5, None),
    ('Health inspection prep', ['Jamal', 'Pete', 'Bernard'], 1, 3, None),
    ('Marketing sync', ['Marco', 'Rosa', 'Pete', 'Aiko'], 1, 5, 'Wednesday'),
    ('Catering review', ['Sandra', 'Jamal', 'Rosa', 'Pete'], 1, 4, 'Wednesday'),
    ('Inventory', ['Jamal', 'Rosa', 'Bernard'], 1, 7, None),
    ('Training', ['Sandra', 'Bernard'], 2, 2, None),
    ('Owners meeting', ['Rosa', 'Bernard'], 2, 6, None),
]
EXPECTED = expected("004", ROOMS, MEETINGS)


def check(run):
    return check_file("004", ROOMS, MEETINGS, run, EXPECTED)
