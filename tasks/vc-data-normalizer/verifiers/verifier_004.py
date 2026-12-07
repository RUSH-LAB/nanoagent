"""Use case 004 of vc-data-normalizer: each company in dollars with its round and batch, and the totals."""

from startups import answer, check_answer

# The companies the prompt lists: (company, funding text, batch).
RECORDS = [
    ('Vantage Chips', 'US$40M Series C', 'W16'),
    ('Lark Learning', 'GBP 2.4 million seed', 'Spring 2025'),
    ('Pinecone Health', 'unknown', 'S2014'),
    ('Rivet Robotics', '$900k', 'X25'),
    ('Saffron Kitchens', 'EUR 12m Series B', 'W22'),
]
EXPECTED = answer(RECORDS)


def check(run):
    return check_answer(run, EXPECTED)
