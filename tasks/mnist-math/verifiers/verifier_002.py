"""Use case 002 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images.
DIGITS = [
    "236176", "8696", "6646", "6061", "6924", "7215", "6078", "6857", "6252", "5275",
    "8956", "4366", "9633", "8073", "9246", "7601", "5169", "9745", "4293", "5395",
    "6522", "6969", "9661", "6472", "3594", "8136", "5936", "7845", "8086", "8877",
    "5953", "5667", "3368", "4187", "7526", "6800",
]
EXPECTED = solve("subtract", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
