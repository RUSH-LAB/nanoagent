"""Use case 003 of aiib-delegation-entitlement: ENV's Bangkok mission, the flights told in the prompt."""

import delegation

FOLDER = delegation.CASES / "files/003"
# The flights and fares as the prompt tells them (no first class on any).
OPTIONS = [
    {"travelers": ["Ana Ruiz"], "legs": [240], "fares": {"economy": 56000, "business": 178000, "first": None}},
    {"travelers": ["Arjun Mehta"], "legs": [110], "fares": {"economy": 21000, "business": 69000, "first": None}},
    {"travelers": ["Jonas Weber"], "legs": [210, 160], "fares": {"economy": 64000, "business": 205000, "first": None}},
]


def compute():
    return delegation.solve(
        FOLDER,
        OPTIONS,
        "ENV",
        [
            ("Ana Ruiz", "mission", "business"),
            ("Arjun Mehta", "mission", "business"),
            ("Jonas Weber", "mission", "business"),
        ],
    )


EXPECTED = compute()


def check(run):
    return delegation.check(run, EXPECTED)
