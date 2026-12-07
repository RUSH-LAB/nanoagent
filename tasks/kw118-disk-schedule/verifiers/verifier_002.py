"""Use case 002 of kw118-disk-schedule: the schedules its prompt asks for."""

from disk import check_lines, lines

# What the prompt says: cylinders, head, requests in arrival order, policies asked for in order, the head's direction.
EXPECTED = lines(100, 50, [45, 55, 30, 70, 62], ['sstf'], 'up')


def check(run):
    return check_lines(run, EXPECTED)
