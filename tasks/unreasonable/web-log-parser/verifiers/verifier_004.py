"""Use case 004 of web-log-parser: only 9:00 up to 10:00: the entry at exactly 10:00:00 is outside the hour."""

from weblog import answer, check_answer

# The time window as the prompt states it, in the log's own clock.
EXPECTED = answer("004", "error.log", since="2026/11/30 09:00:00", until="2026/11/30 10:00:00")


def check(run):
    return check_answer(run, EXPECTED)
