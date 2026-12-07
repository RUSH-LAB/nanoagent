"""Use case 001 of survivor-alliance: an idol, an extra vote and a block, then a revote."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Megan", "Josh", "Tasha", "Rob", "Lindsay", "Carlos"],
    alliance=["Megan", "Tasha", "Lindsay"],
    you="Megan",
    votes=[("Megan", "Josh"), ("Josh", "Tasha"), ("Tasha", "Rob"), ("Rob", "Tasha"), ("Lindsay", "Josh"), ("Carlos", "Josh")],
    idols=["Josh"],
    extra_votes=[("Megan", "Rob")],
    blocks=["Lindsay"],
    revotes=[("Megan", "Tasha"), ("Josh", "Tasha"), ("Lindsay", "Tasha"), ("Carlos", "Rob")],
)


def check(run):
    return check_answer(run, EXPECTED)
