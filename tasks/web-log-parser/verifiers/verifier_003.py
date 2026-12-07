"""Use case 003 of web-log-parser: a PHP site: permission denied on the PHP socket and a missing include, though both mention upstream."""

from weblog import answer, check_answer

EXPECTED = answer("003", "error.log")


def check(run):
    return check_answer(run, EXPECTED)
