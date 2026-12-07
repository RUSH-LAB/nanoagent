"""Writes verifiers 001, 002, 004 and 005 (003 is hand-written: its flights are told in the prompt). Run from the worktree."""

from pathlib import Path

FOLDER = Path.cwd() / "tasks/aiib-delegation-entitlement/verifiers"
CASES = {
    "001": (
        "the Jakarta mission INF plans, flights from the travel desk's quote",
        "Quote - Jakarta mission 15 March.eml",
        "INF",
        [("Yuki Sato", "mission", "business"), ("Priya Nair", "mission", "first"), ("Kwame Asante", "mission", "economy"), ("Sam Okafor", "mission", "business")],
    ),
    "002": (
        "HR's Singapore training course, flights from the travel desk's quote",
        "RE_ Singapore course flights.eml",
        "HR",
        [("Sophie Laurent", "training", "business"), ("Aisha Bello", "training", "business"), ("Nina Popescu", "mission", "economy"), ("Diego Alvarez", "mission", "business")],
    ),
    "004": (
        "Finance's Seoul roadshow, flights from the travel desk's quote",
        "Seoul roadshow - flight options.eml",
        "FIN",
        [
            ("Lin Hao", "mission", "first"),
            ("Elena Petrova", "mission", "business"),
            ("Hugo Lam", "mission", "economy"),
            ("Kenji Watanabe", "mission", "business"),
            ("Chen Wei", "mission", "economy"),
        ],
    ),
    "005": (
        "CEIU's Ulaanbaatar evaluation mission, flights from the travel desk's quote",
        "Ulaanbaatar evaluation mission - quote.eml",
        "CEIU",
        [("Hassan Qureshi", "mission", "business"), ("Laila Karimi", "mission", "first"), ("Ingrid Johansson", "mission", "business"), ("Julia Santos", "mission", "business")],
    ),
}

for case, (doc, eml, unit, travelers) in CASES.items():
    rows = "\n".join(f'            ("{name}", "{purpose}", "{cabin}"),' for name, purpose, cabin in travelers)
    (FOLDER / f"verifier_{case}.py").write_text(
        f'''"""Use case {case} of aiib-delegation-entitlement: {doc}."""

import delegation

FOLDER = delegation.CASES / "files/{case}"


def compute():
    return delegation.solve(
        FOLDER,
        delegation.quoted_options(FOLDER / "{eml}"),
        "{unit}",
        [
{rows}
        ],
    )


EXPECTED = compute()


def check(run):
    return delegation.check(run, EXPECTED)
''',
        encoding="utf-8",
    )
