"""Use case 010 of regex-from-examples: the bin location label format the attached warehouse handbook section describes; TARGET is the pattern that allows exactly it."""

from fields import check_pattern

TARGET = '[A-HJ-NP-T]-(?:0[1-9]|[1-3]\\d|4[0-8])-[A-F]-(?:[1-9]|1[0-2])'
EXPECTED = [f"Pattern: {TARGET}"]


def check(run):
    return check_pattern(run, TARGET)
