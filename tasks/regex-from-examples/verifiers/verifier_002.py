"""Use case 002 of regex-from-examples: the time24 format the message describes; TARGET is the student's pattern for it."""

from fields import check_pattern

TARGET = '(?:[01][0-9]|2[0-3]):[0-5][0-9]'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
