"""Use case 006 of gapmap-venn-regions: look-alike tags llm, llms, large language model and language model."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('llm', 'language model', 'retrieval')
EXPECTED = solve("006", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
