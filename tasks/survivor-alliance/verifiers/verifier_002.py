"""Use case 002 of survivor-alliance: a deadlocked revote with no rock result: the immune and the idol-protected don't draw."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Derek", "Priya", "Marcus", "Kelly", "Owen", "Bianca", "Trent", "Sofia"],
    alliance=["Priya", "Kelly", "Trent"],
    you="Priya",
    votes=[("Derek", "Owen"), ("Priya", "Owen"), ("Kelly", "Owen"), ("Marcus", "Trent"), ("Owen", "Trent"), ("Sofia", "Trent"), ("Trent", "Bianca"), ("Bianca", "Priya")],
    immune=["Derek"],
    idols=["Bianca"],
    revotes=[("Derek", "Owen"), ("Priya", "Owen"), ("Kelly", "Owen"), ("Marcus", "Trent"), ("Bianca", "Trent"), ("Sofia", "Trent")],
)


def check(run):
    return check_answer(run, EXPECTED)
