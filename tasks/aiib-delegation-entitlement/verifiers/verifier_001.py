"""Use case 001 of aiib-delegation-entitlement: the Jakarta mission INF plans, flights from the travel desk's quote."""

import delegation

FOLDER = delegation.CASES / "files/001"


def compute():
    return delegation.solve(
        FOLDER,
        delegation.quoted_options(FOLDER / "Quote - Jakarta mission 15 March.eml"),
        "INF",
        [
            ("Yuki Sato", "mission", "business"),
            ("Priya Nair", "mission", "first"),
            ("Kwame Asante", "mission", "economy"),
            ("Sam Okafor", "mission", "business"),
        ],
    )


EXPECTED = compute()


def check(run):
    return delegation.check(run, EXPECTED)
