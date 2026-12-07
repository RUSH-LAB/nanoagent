"""Use case 004 of aiib-delegation-entitlement: Finance's Seoul roadshow, flights from the travel desk's quote."""

import delegation

FOLDER = delegation.CASES / "files/004"


def compute():
    return delegation.solve(
        FOLDER,
        delegation.quoted_options(FOLDER / "Seoul roadshow - flight options.eml"),
        "FIN",
        [
            ("Lin Hao", "mission", "first"),
            ("Elena Petrova", "mission", "business"),
            ("Hugo Lam", "mission", "economy"),
            ("Kenji Watanabe", "mission", "business"),
            ("Chen Wei", "mission", "economy"),
        ],
    )


EXPECTED = compute()


def check(run):
    return delegation.check(run, EXPECTED)
