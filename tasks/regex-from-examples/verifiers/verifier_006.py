"""Use case 006 of regex-from-examples: the Canadian postal code format the message describes; TARGET is the pattern that allows exactly it."""

from fields import check_pattern

TARGET = '[ABCEGHJ-NPRSTVXY]\\d[ABCEGHJ-NPRSTV-Z] \\d[ABCEGHJ-NPRSTV-Z]\\d'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
