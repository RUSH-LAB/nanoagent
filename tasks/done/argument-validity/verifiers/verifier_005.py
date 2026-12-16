"""Use case 005 of argument-validity: who takes the car on Saturday, from a sister's text."""

from validity import answer, check_answer

ARGUMENTS = [
    (
        {
            "T": "Tom takes the car on Saturday",
            "A": "Ana takes the car on Saturday",
            "W": "Ana goes to the wedding",
            "F": "Tom has a football match on Saturday",
        },
        [
            ("Either Tom or Ana is taking the car on Saturday.", "T or A"),
            ("Ana is going to the wedding", "W"),
            ("having the car is necessary for going to the wedding", "W -> A"),
            ("Tom takes the car if he has a football match", "F -> T"),
            ("he does have one on Saturday", "F"),
        ],
        ("So both of them are using the car on Saturday.", "T and A"),
    ),
]
EXPECTED = answer(ARGUMENTS)


def check(run):
    return check_answer(run, EXPECTED)
