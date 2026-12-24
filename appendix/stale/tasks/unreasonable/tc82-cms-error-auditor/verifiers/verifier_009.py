"""Use case 009 of tc82-cms-error-auditor: the weekly national sketch, whose ingest split words at curly apostrophes, with a cut-off line and a capture restart."""

from cms import audit, check_answer

EXPECTED = audit("009")


def check(run):
    return check_answer(run, EXPECTED)
