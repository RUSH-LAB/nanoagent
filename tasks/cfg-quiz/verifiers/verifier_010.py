"""Use case 010 of cfg-quiz: four leftmost derivations in the TA's balanced parentheses grammar, of strings of length 6, 8, 10 and 12."""

from quiz import FILES, check_run, expected, read_grammars, Request

PARENTHESES = ("(", ")")
LECTURE = read_grammars(FILES / "010" / "lecture14-grammar.txt", PARENTHESES)[0]
REQUEST = Request(PARENTHESES, [("derive", 5)] * 4, derive_grammar=LECTURE, derive_lengths=[6, 8, 10, 12])
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "010")
