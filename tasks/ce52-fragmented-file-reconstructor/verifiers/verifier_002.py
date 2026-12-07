"""Use case 002 of ce52-fragmented-file-reconstructor: a short part and a missing tail."""

from reassemble import answer, check_answer

# The file's size the prompt gives, and the name it asks the file to be saved as.
NAME = "notes_export.md"
EXPECTED = answer("002", "pieces", 657, NAME)


def check(run):
    return check_answer(run, EXPECTED, NAME)
