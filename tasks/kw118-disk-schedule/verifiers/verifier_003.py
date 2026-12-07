"""Use case 003 of kw118-disk-schedule: the schedules its prompt asks for."""

from disk import check_lines, lines

# What the prompt says: cylinders, head, requests in arrival order, policies asked for in order, the head's direction.
EXPECTED = lines(5000, 2150, [2069, 1212, 2296, 2800, 544, 1618, 356, 1523, 4965, 3681], ['fcfs', 'sstf', 'scan'], 'up')


def check(run):
    return check_lines(run, EXPECTED)
