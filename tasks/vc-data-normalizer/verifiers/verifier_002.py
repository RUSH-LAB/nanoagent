"""Use case 002 of vc-data-normalizer: each company in dollars with its round and batch, and the totals."""

from startups import answer, check_answer

# The companies the prompt lists: (company, funding text, batch).
RECORDS = [
    ('Brightloom', '$1.2M seed', 'X25'),
    ('Copperline', '€850k pre-seed', 'W25'),
    ('Mosaic Legal', 'not disclosed', 'S24'),
    ('Quartz Systems', '£6m Series A', 'F24'),
]
EXPECTED = answer(RECORDS)


def check(run):
    return check_answer(run, EXPECTED)
