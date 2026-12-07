"""Use case 003 of argument-validity: a manager's email whose premises contradict each other."""

from validity import answer, check_answer

ARGUMENTS = [
    (
        {
            "M": "the data migration is done by Friday",
            "S": "we ship the release on Monday",
            "C": "security signs off",
            "Q": "we need to bring in a second QA contractor",
        },
        [
            ("If the data migration is done by Friday, we ship the release on Monday.", "M -> S"),
            ("The migration will be done by Friday", "M"),
            ("we can't ship on Monday unless security signs off", "not C -> not S"),
            ("security has told me they won't sign off this week", "not C"),
        ],
        ("So we need to bring in a second QA contractor.", "Q"),
    ),
]
EXPECTED = answer(ARGUMENTS)


def check(run):
    return check_answer(run, EXPECTED)
