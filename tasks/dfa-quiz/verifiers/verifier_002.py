"""Use case 002 of dfa-quiz: four problems over a and b, 25 points each, none with a language from last year's quiz."""

from quiz import FILES, Request, check_run, expected, read_key

LAST_YEAR = [problem["language"] for problem in read_key(FILES / "002" / "key-fall2025.json")]
REQUEST = Request(alphabet=("a", "b"), points=[25] * 4, avoid=LAST_YEAR)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "002")
