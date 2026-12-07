"""Use case 005 of kw118-page-translate: each access's translation or fault."""

from translate import answer, check_answer, entry, request

# The page table and accesses, as the prompt gives them.
ENTRIES = [
    entry(0, True, 3, False),
    entry(1, True, 0, True),
    entry(2, False, 0, True),
    entry(3, True, 2, True),
]
REQUESTS = [request(5, "R"), request(5, "W"), request(20, "W"), request(33, "R"), request(63, "W"), request(64, "R"), request(100, "W"), request(127, "R"), request(128, "R"), request(48, "W")]
EXPECTED = answer(16, 8, 4, ENTRIES, REQUESTS)


def check(run):
    return check_answer(run, EXPECTED)
