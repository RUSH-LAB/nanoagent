"""Use case 009 of regex-from-examples: the discount percentage format the message describes; TARGET is the pattern that allows exactly it."""

from fields import check_pattern

TARGET = '(?:\\d|[1-9]\\d)(?:\\.\\d{1,2})?|100(?:\\.0{1,2})?'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
