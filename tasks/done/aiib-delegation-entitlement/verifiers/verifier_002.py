"""Use case 002 of aiib-delegation-entitlement: HR's Singapore training course, flights from the travel desk's quote."""

import delegation

FOLDER = delegation.CASES / "files/002"


def compute():
    return delegation.solve(
        FOLDER,
        delegation.quoted_options(FOLDER / "RE_ Singapore course flights.eml"),
        "HR",
        [
            ("Sophie Laurent", "training", "business"),
            ("Aisha Bello", "training", "business"),
            ("Nina Popescu", "mission", "economy"),
            ("Diego Alvarez", "mission", "business"),
        ],
    )


EXPECTED = compute()


def check(run):
    return delegation.check(run, EXPECTED)
