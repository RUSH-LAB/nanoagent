"""Use case 001 of kw118-disk-schedule: the schedules its prompt asks for."""

from disk import check_lines, lines

# What the prompt says: cylinders, head, requests in arrival order, policies asked for in order, the head's direction.
EXPECTED = lines(200, 53, [98, 183, 37, 122, 14, 124, 65, 67], ['scan'], 'down')


def check(run):
    return check_lines(run, EXPECTED)
