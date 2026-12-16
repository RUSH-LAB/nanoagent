"""Use case 008 of regex-from-examples: the US phone number format the message describes; TARGET is the pattern that allows exactly it."""

from fields import check_pattern

TARGET = '(?:\\([2-9]\\d{2}\\) |[2-9]\\d{2}-)[2-9]\\d{2}-\\d{4}'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
