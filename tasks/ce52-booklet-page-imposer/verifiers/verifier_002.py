"""Use case 002 of ce52-booklet-page-imposer: a newsletter PDF, its pages in reading order."""

from booklet import CASES, answer, check_answer, pdf_pages

PAGES = list(range(1, pdf_pages(CASES / "files/002/newsletter.pdf") + 1))
EXPECTED = answer(PAGES)


def check(run):
    return check_answer(run, PAGES)
