"""Use case 007 of regex-from-examples: the day/month birthday format the message describes; TARGET is the pattern that allows exactly it."""

from fields import check_pattern

TARGET = '(?:0[1-9]|[12]\\d)/(?:0[1-9]|1[0-2])|30/(?:0[13-9]|1[0-2])|31/(?:0[13578]|1[02])'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
