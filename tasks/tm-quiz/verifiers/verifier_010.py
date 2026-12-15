"""Use case 010 of tm-quiz: a debugging problem for the TA's draft a^n b^n decider."""

from quiz import FILES, check_run, expected, Request
from tm import read_jflap

DRAFT = read_jflap(FILES / "010" / "anbn-draft.jff", ("a", "b"))
REQUEST = Request(
    ("a", "b"),
    [("debug", 15)],
    debug_machine=DRAFT,
    debug_language={"alphabet": ["a", "b"], "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "010")
