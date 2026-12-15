"""Use case 008 of refill-too-soon: hydroxychloroquine is not schedule II, and oxycodone-acetaminophen is."""

from refill import answer, check_answer

EXPECTED = answer("008")


def check(run):
    return check_answer(run, EXPECTED)
