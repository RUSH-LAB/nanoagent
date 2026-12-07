"""Use case 004 of ce52-fragmented-file-reconstructor: one part from another version, overlapping parts on both sides."""

from reassemble import answer, check_answer

# The file's size the prompt gives, and the name it asks the file to be saved as.
NAME = "results.csv"
EXPECTED = answer("004", "chunks", 1545, NAME)


def check(run):
    return check_answer(run, EXPECTED, NAME)
