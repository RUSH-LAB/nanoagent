"""Use case 004 of kw118-disk-schedule: the schedules its prompt asks for."""

from disk import check_lines, lines

# What the prompt says: cylinders, head, requests in arrival order, policies asked for in order, the head's direction.
EXPECTED = lines(64, 12, [40, 19, 33, 27, 51], ['scan'], 'up')


def check(run):
    return check_lines(run, EXPECTED)
