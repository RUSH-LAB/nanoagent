"""Use case 003 of regex-from-examples: the semver format the message describes; TARGET is the student's pattern for it."""

from fields import check_pattern

TARGET = '(?:0|[1-9][0-9]*)\\.(?:0|[1-9][0-9]*)\\.(?:0|[1-9][0-9]*)'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
