"""Use case 003 of ce52-fragmented-file-reconstructor: parts from two versions of the file, and a gap."""

from reassemble import answer, check_answer

# The file's size the prompt gives, and the name it asks the file to be saved as.
NAME = "readings.csv"
EXPECTED = answer("003", "downloads", 2482, NAME)


def check(run):
    return check_answer(run, EXPECTED, NAME)
