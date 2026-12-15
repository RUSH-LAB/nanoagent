from translate import answer, check_answer, entry, request

ENTRIES = [entry(0, True, 0, False), entry(1, False, 0, False), entry(2, True, 0, True), entry(3, True, 0, False)]
REQUESTS = [
    request(69, "W"), request(5, "R"), request(101, "W"), request(101, "R"),
    request(5, "W"), request(69, "R"), request(37, "R"),
]
EXPECTED = answer(32, 4, 1, ENTRIES, REQUESTS)


def check(run):
    return check_answer(run, EXPECTED)
