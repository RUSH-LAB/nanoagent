"""Use case 001 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images.
DIGITS = [
    "7232", "7387", "9854", "5877", "4880", "8151", "2823", "7402", "5521", "3004",
    "7533", "6100", "4009", "3673", "2109", "1032", "9934", "3468", "6183", "1323",
    "5039", "2683", "2843", "2028", "6640", "2706", "8146", "4417", "2826", "9308",
    "9083", "7737", "5905", "6452", "8319", "4689", "4734", "4428", "1922", "3782",
    "7445", "4588", "3901", "1796", "2516", "4920", "7820", "3243", "1326", "2025",
]
EXPECTED = solve("add", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
