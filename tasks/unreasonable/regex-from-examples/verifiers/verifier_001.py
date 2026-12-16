"""Use case 001 of regex-from-examples: the octet format the message describes; TARGET is the student's pattern for it."""

from fields import check_pattern

TARGET = '(?:[0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
