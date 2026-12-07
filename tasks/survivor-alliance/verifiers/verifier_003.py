"""Use case 003 of survivor-alliance: an ally's idol on the top vote-getter sends the runner-up home."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Jess", "Malik", "Courtney", "Sam", "Dominic", "Ruth"],
    alliance=["Malik", "Jess", "Ruth"],
    you="Malik",
    votes=[("Jess", "Malik"), ("Courtney", "Malik"), ("Dominic", "Malik"), ("Malik", "Courtney"), ("Sam", "Ruth"), ("Ruth", "Courtney")],
    idols=["Malik"],
)


def check(run):
    return check_answer(run, EXPECTED)
