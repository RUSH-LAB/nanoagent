"""Use case 004 of survivor-alliance: a final-four vote that deadlocks goes to fire-making between the tied pair."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Tess", "Uma", "Vic", "Wren"],
    alliance=["Tess", "Uma"],
    you="Uma",
    votes=[("Tess", "Vic"), ("Uma", "Vic"), ("Vic", "Tess"), ("Wren", "Tess")],
    revotes=[("Uma", "Vic"), ("Wren", "Tess")],
    final_four="vote",
    fire_winner="Tess",
)


def check(run):
    return check_answer(run, EXPECTED)
