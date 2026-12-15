"""Use case 009 of stoich-yield: a notebook page, Al + KOH + H2SO4 + H2O to KAl(SO4)2·12H2O + H2, yield of the alum: three weighed reactants and one in excess, a hydrate product."""

from stoich import check_answer, from_page

# The product whose yield the request asks for; the reaction and the masses are read from the attached page.
EXPECTED = from_page("009", "alum_notebook.txt", "KAl(SO4)2·12H2O")


def check(run):
    return check_answer(run, EXPECTED)
