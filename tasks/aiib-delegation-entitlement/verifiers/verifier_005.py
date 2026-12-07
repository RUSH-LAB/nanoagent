"""Use case 005 of aiib-delegation-entitlement: CEIU's Ulaanbaatar evaluation mission, flights from the travel desk's quote."""

import delegation

FOLDER = delegation.CASES / "files/005"


def compute():
    return delegation.solve(
        FOLDER,
        delegation.quoted_options(FOLDER / "Ulaanbaatar evaluation mission - quote.eml"),
        "CEIU",
        [
            ("Hassan Qureshi", "mission", "business"),
            ("Laila Karimi", "mission", "first"),
            ("Ingrid Johansson", "mission", "business"),
            ("Julia Santos", "mission", "business"),
        ],
    )


EXPECTED = compute()


def check(run):
    return delegation.check(run, EXPECTED)
