"""Use case 007 of stoich-yield: a lab handout's net ionic equation, Cu + NO3^- + H^+ to Cu^2+ + NO + H2O, yield of NO: only the charge makes the balancing unique."""

from stoich import check_answer, from_page

# The product whose yield the request asks for; the reaction and the masses are read from the attached page.
EXPECTED = from_page("007", "prelab8.txt", "NO")


def check(run):
    return check_answer(run, EXPECTED)
