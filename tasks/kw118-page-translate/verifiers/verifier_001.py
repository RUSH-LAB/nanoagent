"""Use case 001 of kw118-page-translate: each access's translation or fault."""

from translate import answer, check_answer, entry, request

# The page table and accesses, as the prompt gives them.
ENTRIES = [
    entry(0, True, 1, True),
    entry(1, True, 0, False),
    entry(2, False, 0, True),
    entry(3, True, 1, False),
]
REQUESTS = [request(0, "R"), request(7, "W"), request(8, "R"), request(9, "W"), request(15, "R"), request(16, "R"), request(23, "W"), request(24, "R"), request(30, "W"), request(31, "R"), request(32, "R")]
EXPECTED = answer(8, 4, 2, ENTRIES, REQUESTS)


def check(run):
    return check_answer(run, EXPECTED)
