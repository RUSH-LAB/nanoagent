"""Use case 007 of gapmap-rater-agreement: agreement among R1 and R2 on its ratings.csv."""

from sheet import answer, check_answer

LABELS = ['novel', 'not_novel']  # the study's labels, in codebook order
RATERS = ['R1', 'R2']  # the raters the prompt counts
EXPECTED = answer("007", LABELS, RATERS)


def check(run):
    return check_answer(run, EXPECTED)
