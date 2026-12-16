"""Use case 008 of vc-data-normalizer: each company in dollars with its round and batch, and the totals."""

from startups import answer, check_answer

# The one company the prompt gives: (company, funding text, batch).
RECORDS = [("Fernway", "USD 750 thousand pre-seed", "fall '23")]
EXPECTED = answer(RECORDS)


def check(run):
    return check_answer(run, EXPECTED)
