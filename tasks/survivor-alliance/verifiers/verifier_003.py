"""Use case 003 of survivor-alliance: an ally's idol on the top vote-getter sends the runner-up home."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Nadia", "Omar", "Priya", "Quinn", "Rafe", "Sol"],
    alliance=["Omar", "Nadia", "Sol"],
    you="Omar",
    votes=[("Nadia", "Omar"), ("Priya", "Omar"), ("Rafe", "Omar"), ("Omar", "Priya"), ("Quinn", "Sol"), ("Sol", "Priya")],
    idols=["Omar"],
)


def check(run):
    return check_answer(run, EXPECTED)
