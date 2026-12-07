"""Use case 004 of argument-validity: the six arguments of the worksheet worksheet6.pdf, in its order.

The worksheet was written from these sentences: each argument is its premises, then its conclusion.
"""

from validity import answer, check_answer

ARGUMENTS = [
    (
        {"O": "the door is opened", "A": "the alarm sounds"},
        [("The alarm sounds if the door is opened.", "O -> A"), ("The alarm sounded.", "A")],
        ("Therefore, the door was opened.", "O"),
    ),
    (
        {"B": "Sam boards", "P": "Sam has a valid passport"},
        [("Having a valid passport is a necessary condition for boarding.", "B -> P"), ("Sam boarded.", "B")],
        ("So Sam has a valid passport.", "P"),
    ),
    (
        {"B": "the butler did it", "G": "the gardener did it"},
        [("Either the butler or the gardener did it.", "B or G"), ("The butler did it.", "B")],
        ("Therefore, the gardener did not do it.", "not G"),
    ),
    (
        {"M": "Lee is a member", "F": "Lee gets free entry"},
        [("Being a member is sufficient for free entry.", "M -> F"), ("Lee does not get free entry.", "not F")],
        ("So Lee is not a member.", "not M"),
    ),
    (
        {"L": "the lab is open", "S": "the supervisor is in", "E": "the experiment succeeded"},
        [
            ("The lab is open only if the supervisor is in.", "L -> S"),
            ("The supervisor is not in.", "not S"),
            ("The lab is open.", "L"),
        ],
        ("Therefore, the experiment succeeded.", "E"),
    ),
    (
        {"G": "the meeting goes ahead", "I": "the director is ill"},
        [
            ("The meeting will go ahead unless the director is ill.", "not I -> G"),
            ("The meeting did not go ahead.", "not G"),
        ],
        ("Therefore, the director was ill.", "I"),
    ),
]
EXPECTED = answer(ARGUMENTS)


def check(run):
    return check_answer(run, EXPECTED)
