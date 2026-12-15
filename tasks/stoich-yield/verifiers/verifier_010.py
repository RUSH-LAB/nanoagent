"""Use case 010 of stoich-yield: a batch card, FeCl3 + K4[Fe(CN)6] to Fe4[Fe(CN)6]3 + KCl, yield of the pigment: groups nested in square brackets."""

from stoich import check_answer, from_page

# The product whose yield the request asks for; the reaction and the masses are read from the attached page.
EXPECTED = from_page("010", "prussian_blue_batch.txt", "Fe4[Fe(CN)6]3")


def check(run):
    return check_answer(run, EXPECTED)
