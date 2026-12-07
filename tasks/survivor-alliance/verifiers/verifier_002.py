"""Use case 002 of survivor-alliance: a deadlocked revote with no rock result: the immune and the idol-protected don't draw."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer(
    names=["Gus", "Hana", "Ivo", "Jade", "Kai", "Lena", "Moe", "Nico"],
    alliance=["Hana", "Jade", "Moe"],
    you="Hana",
    votes=[("Gus", "Kai"), ("Hana", "Kai"), ("Jade", "Kai"), ("Ivo", "Moe"), ("Kai", "Moe"), ("Nico", "Moe"), ("Moe", "Lena"), ("Lena", "Hana")],
    immune=["Gus"],
    idols=["Lena"],
    revotes=[("Gus", "Kai"), ("Hana", "Kai"), ("Jade", "Kai"), ("Ivo", "Moe"), ("Lena", "Moe"), ("Nico", "Moe")],
)


def check(run):
    return check_answer(run, EXPECTED)
