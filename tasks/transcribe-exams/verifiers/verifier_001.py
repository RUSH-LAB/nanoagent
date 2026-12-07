"""Use case 001 of transcribe-exams: pages 20 to 24, the last three questions, 36 running from page 22 onto 23, then blank and scrap pages."""

from exam import check_file, expected_file

# The page range as the prompt states it.
EXPECTED = expected_file(20, 24)


def check(run):
    return check_file(run, EXPECTED)
