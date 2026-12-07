"""Use case 005 of ce52-fragmented-file-reconstructor: small ranges, an overlapping retry and an empty part."""

from reassemble import answer, check_answer

# The file's size the prompt gives, and the name it asks the file to be saved as.
NAME = "access.log"
EXPECTED = answer("005", "parts", 2248, NAME)


def check(run):
    return check_answer(run, EXPECTED, NAME)
