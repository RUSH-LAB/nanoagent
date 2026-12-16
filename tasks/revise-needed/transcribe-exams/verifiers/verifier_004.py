"""Use case 004 of transcribe-exams: pages 12 to 16, one constructed-response question a page."""

from exam import check_file, expected_file

# The page range as the prompt states it.
EXPECTED = expected_file(12, 16)


def check(run):
    return check_file(run, EXPECTED)
