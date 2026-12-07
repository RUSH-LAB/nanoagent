"""Use case 005 of receipt-top-item: the photo of the submission's receipt for seed 618008."""

from top_item import check_item, expected

# The receipt in the photo: the submission's receipt for this seed.
SEED = 618008
EXPECTED = expected(SEED)


def check(run):
    return check_item(run, EXPECTED)
