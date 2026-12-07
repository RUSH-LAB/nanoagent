"""Use case 002 of web-log-parser: only entries from the deploy at 14:15 on, the one at exactly 14:15:00 included."""

from weblog import answer, check_answer

# The time window as the prompt states it, in the log's own clock.
EXPECTED = answer("002", "error.log", since="2026/11/24 14:15:00")


def check(run):
    return check_answer(run, EXPECTED)
