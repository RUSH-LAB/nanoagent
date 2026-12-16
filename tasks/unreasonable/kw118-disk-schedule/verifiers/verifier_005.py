"""Use case 005 of kw118-disk-schedule: the schedules its prompt asks for."""

from disk import check_lines, lines

# What the prompt says: cylinders, head, requests in arrival order, policies asked for in order, the head's direction.
EXPECTED = lines(100, 63, [70, 12, 70, 45, 88, 12], ['fcfs', 'scan'], 'up')


def check(run):
    return check_lines(run, EXPECTED)
