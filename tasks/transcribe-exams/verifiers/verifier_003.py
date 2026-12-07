"""Use case 003 of transcribe-exams: pages 1 to 5, the cover page, then multiple-choice questions whose choices are not subquestions."""

from exam import check_file, expected_file

# The page range as the prompt states it.
EXPECTED = expected_file(1, 5)


def check(run):
    return check_file(run, EXPECTED)
