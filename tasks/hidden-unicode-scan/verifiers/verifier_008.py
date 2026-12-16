"""Use case 008 of hidden-unicode-scan: homoglyph word-boundary rules with hyphens and zero-width breaks."""

from hidden import answer, check_answer

NAME = "vendor_invoice.txt"
EXPECTED = answer("008", NAME)


def check(run):
    return check_answer(run, "008", NAME)
