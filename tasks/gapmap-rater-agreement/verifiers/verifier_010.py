"""Use case 010 of gapmap-rater-agreement: agreement among R1, R3 and R5 on its ratings.csv."""

from sheet import answer, check_answer

LABELS = ['novel', 'partly_novel', 'not_novel']  # the study's labels, in codebook order
RATERS = ['R1', 'R3', 'R5']  # the raters the prompt counts
EXPECTED = answer("010", LABELS, RATERS)


def check(run):
    return check_answer(run, EXPECTED)
