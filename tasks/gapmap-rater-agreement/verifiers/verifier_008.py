"""Use case 008 of gapmap-rater-agreement: agreement among R1, R2 and R3 on its ratings.csv."""

from sheet import answer, check_answer

LABELS = ['novel', 'partly_novel', 'not_novel']  # the study's labels, in codebook order
RATERS = ['R1', 'R2', 'R3']  # the raters the prompt counts
EXPECTED = answer("008", LABELS, RATERS)


def check(run):
    return check_answer(run, EXPECTED)
