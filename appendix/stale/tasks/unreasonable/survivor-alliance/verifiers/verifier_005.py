"""Use case 005 of survivor-alliance: a tie with no revote yet: the blocked voter revotes too."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Kyle", "Noura", "Brett", "Leo", "Chloe"],
    alliance=["Noura", "Chloe"],
    you="Chloe",
    votes=[("Kyle", "Noura"), ("Brett", "Noura"), ("Noura", "Brett"), ("Chloe", "Brett"), ("Leo", "Noura")],
    immune=["Chloe"],
    blocks=["Leo"],
)


def check(run):
    return check_answer(run, EXPECTED)
