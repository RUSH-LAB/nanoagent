"""Use case 006 of web-log-parser: a pottery shop's log after a PHP upgrade: permission problems on the FastCGI socket count as permission denied, not upstream."""

from weblog import answer, check_answer

EXPECTED = answer("006", "error.log")


def check(run):
    return check_answer(run, EXPECTED)
