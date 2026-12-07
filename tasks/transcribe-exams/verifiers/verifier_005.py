"""Use case 005 of transcribe-exams: pages 18 to 22, 36 starts on the last page but continues past it, so it is left out."""

from exam import check_file, expected_file

# The page range as the prompt states it.
EXPECTED = expected_file(18, 22)


def check(run):
    return check_file(run, EXPECTED)
