"""Use case 009 of gapmap-rater-agreement: agreement among R1, R2, R3 and R4 on its ratings.csv."""

from sheet import answer, check_answer

LABELS = ['novel', 'partly_novel', 'not_novel']  # the study's labels, in codebook order
RATERS = ['R1', 'R2', 'R3', 'R4']  # the raters the prompt counts
EXPECTED = answer("009", LABELS, RATERS)


def check(run):
    return check_answer(run, EXPECTED)
