"""Use case 002 of transcribe-exams: pages 23 to 27, no complete question: 36 starts on page 22, before the range."""

from exam import check_file, expected_file

# The page range as the prompt states it.
EXPECTED = expected_file(23, 27)


def check(run):
    return check_file(run, EXPECTED)
