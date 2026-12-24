"""Use case 004 of survivor-alliance: a final-four vote that deadlocks goes to fire-making between the tied pair."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Hannah", "Gabby", "Tony", "Erin"],
    alliance=["Hannah", "Gabby"],
    you="Gabby",
    votes=[("Hannah", "Tony"), ("Gabby", "Tony"), ("Tony", "Hannah"), ("Erin", "Hannah")],
    revotes=[("Gabby", "Tony"), ("Erin", "Hannah")],
    final_four="vote",
    fire_winner="Hannah",
)


def check(run):
    return check_answer(run, EXPECTED)
