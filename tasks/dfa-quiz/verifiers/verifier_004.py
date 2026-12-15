"""Use case 004 of dfa-quiz: the key for last spring's two midterm questions, whose rubric must catch the students' wrong JFLAP answers."""

from quiz import FILES, Request, check_run, expected, read_jflap

BINARY = ["0", "1"]
# The languages of the handout's two questions, read from its prose, which code cannot parse.
MIDTERM = [
    # The number of 1s is a multiple of 3.
    {"alphabet": BINARY, "match": "all", "conditions": [{"kind": "count_mod", "symbol": "1", "modulus": 3, "remainder": 0}]},
    # Contains 101 as a substring.
    {"alphabet": BINARY, "match": "all", "conditions": [{"kind": "contains", "word": "101"}]},
]
WRONG = FILES / "004" / "wrong-answers"
CATCH = {
    0: [read_jflap(WRONG / "q4_mpatel.jff", BINARY), read_jflap(WRONG / "q4_dkim.jff", BINARY)],
    1: [read_jflap(WRONG / "q5_alopez.jff", BINARY), read_jflap(WRONG / "q5_tnguyen.jff", BINARY)],
}
REQUEST = Request(alphabet=("0", "1"), points=[15, 15], given=MIDTERM, handout="midterm-spring2026.tex", catch=CATCH)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "004")
