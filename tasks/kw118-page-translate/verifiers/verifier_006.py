from translate import answer, check_answer, entry, request

ENTRIES = [entry(0, True, 7, True), entry(2, True, 6, False)]
REQUESTS = [
    request(-1, "R"), request(0, "W"), request(63, "R"), request(64, "R"), request(127, "W"),
    request(128, "R"), request(191, "W"), request(192, "R"), request(511, "R"),
]
EXPECTED = answer(64, 3, 8, ENTRIES, REQUESTS)


def check(run):
    return check_answer(run, EXPECTED)
