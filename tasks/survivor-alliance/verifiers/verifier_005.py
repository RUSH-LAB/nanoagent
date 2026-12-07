"""Use case 005 of survivor-alliance: a tie with no revote yet: the blocked voter revotes too."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Xan", "Yara", "Zed", "Abe", "Bea"],
    alliance=["Yara", "Bea"],
    you="Bea",
    votes=[("Xan", "Yara"), ("Zed", "Yara"), ("Yara", "Zed"), ("Bea", "Zed"), ("Abe", "Yara")],
    immune=["Bea"],
    blocks=["Abe"],
)


def check(run):
    return check_answer(run, EXPECTED)
