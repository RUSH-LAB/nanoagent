"""Use case 001 of survivor-alliance: an idol, an extra vote and a block, then a revote."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Ava", "Ben", "Cara", "Dan", "Eve", "Finn"],
    alliance=["Ava", "Cara", "Eve"],
    you="Ava",
    votes=[("Ava", "Ben"), ("Ben", "Cara"), ("Cara", "Dan"), ("Dan", "Cara"), ("Eve", "Ben"), ("Finn", "Ben")],
    idols=["Ben"],
    extra_votes=[("Ava", "Dan")],
    blocks=["Eve"],
    revotes=[("Ava", "Cara"), ("Ben", "Cara"), ("Eve", "Cara"), ("Finn", "Dan")],
)


def check(run):
    return check_answer(run, EXPECTED)
