"""Use case 001 of ce52-fragmented-file-reconstructor: retried ranges that overlap and agree, a short part and an empty one."""

from reassemble import answer, check_answer

# The file's size the prompt gives, and the name it asks the file to be saved as.
NAME = "sensor_export.csv"
EXPECTED = answer("001", "parts", 2186, NAME)


def check(run):
    return check_answer(run, EXPECTED, NAME)
