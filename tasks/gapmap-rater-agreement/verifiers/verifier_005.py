"""Use case 005 of gapmap-rater-agreement: agreement among R2, R4 on its ratings.csv."""

from sheet import answer, check_answer

LABELS = ["novel", "partly_novel", "not_novel"]  # the study's labels, in codebook order
RATERS = ["R2", "R4"]  # the raters the prompt counts
EXPECTED = answer("005", LABELS, RATERS)


def check(run):
    return check_answer(run, EXPECTED)
