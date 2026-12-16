"""Use case 001 of zl166-balanced-batch-planner: nine test suites on three CI runners."""

from batches import check_answer, expected

# The items (name, minutes) and the number of batches, as the message gives them.
ITEMS, COUNT = [("test_auth", 14), ("test_billing", 22), ("test_search", 9), ("test_api", 17), ("test_ui", 11),
         ("test_export", 6), ("test_sync", 19), ("test_admin", 8), ("test_reports", 13)], 3
EXPECTED = expected(ITEMS, COUNT)


def check(run):
    return check_answer(run, ITEMS, COUNT, EXPECTED)
