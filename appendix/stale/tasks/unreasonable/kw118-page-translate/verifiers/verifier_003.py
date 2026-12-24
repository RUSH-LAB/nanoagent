"""Use case 003 of kw118-page-translate: each access's translation or fault."""

from translate import answer, check_answer, entry, request

# The page table and accesses, as the prompt gives them.
ENTRIES = [
    entry(0, True, 2, True),
    entry(1, False, 0, False),
    entry(2, True, 2, False),
    entry(3, True, 0, True),
    entry(4, False, 0, True),
    entry(5, True, 3, False),
    entry(6, True, 1, True),
    entry(7, False, 0, False),
]
REQUESTS = [request(1500, "W"), request(2100, "R"), request(2100, "W"), request(100, "W"), request(5000, "R"), request(3071, "W"), request(7200, "W"), request(5120, "W"), request(8191, "R"), request(8192, "R"), request(6143, "R")]
EXPECTED = answer(1024, 8, 4, ENTRIES, REQUESTS)


def check(run):
    return check_answer(run, EXPECTED)
