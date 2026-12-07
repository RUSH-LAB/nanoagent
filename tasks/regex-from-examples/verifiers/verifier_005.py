"""Use case 005 of regex-from-examples: the hex_color format the message describes; TARGET is the student's pattern for it."""

from fields import check_pattern

TARGET = '#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
