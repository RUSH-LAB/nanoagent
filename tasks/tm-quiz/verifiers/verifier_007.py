"""Use case 007 of tm-quiz: traces of the TA's lecture 16 machine on aabb, aab and ba."""

from quiz import FILES, check_run, expected, Request
from tm import read_jflap

LECTURE = read_jflap(FILES / "007" / "lecture16-anbn.jff", ("a", "b"))
REQUEST = Request(("a", "b"), [("trace", 5)] * 3, trace_machine=LECTURE, trace_inputs=["aabb", "aab", "ba"])
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "007")
