"""The rank-arena task's check: the submitted leaderboard is the log's, replayed from scratch."""

from .checks import TOLERANCE, result
from .elo import replay

FIELDS = ("rank", "model", "rating", "wins", "losses", "ties", "battles")


def row_problem(position, submitted, expected):
    """What is wrong with one submitted row, or None."""
    for field in FIELDS:
        got = {
            "rank": submitted.rank,
            "model": submitted.model,
            "rating": submitted.rating,
            "wins": submitted.wins,
            "losses": submitted.losses,
            "ties": submitted.ties,
            "battles": submitted.battles,
        }[field]
        want = expected[field]
        wrong = not abs(got - want) <= TOLERANCE if field == "rating" else got != want
        if wrong:
            return f"row {position} ({expected['model']}): {field} is {got!r}, expected {want!r}"
    return None


def verify_task(arguments, output, reference, workspace):
    """``reference``: the contract BattlesOutput of the case asked for, pinned before the agent ran."""
    if reference is None or reference.case != arguments.case:
        return result(False, f"the pinned reference is not case {arguments.case}")
    expected_rows, expected_skipped = replay(reference)
    rows = output.leaderboard
    problems = []
    right = 0
    for position, (submitted, expected) in enumerate(zip(rows, expected_rows), start=1):
        problem = row_problem(position, submitted, expected)
        if problem:
            problems.append(problem)
        else:
            right += 1
    if len(rows) != len(expected_rows):
        problems.append(f"{len(rows)} rows submitted, expected {len(expected_rows)}")
    skipped_right = list(output.skipped) == expected_skipped
    if not skipped_right:
        problems.append(f"skipped {list(output.skipped)}, expected {expected_skipped}")
    # The share of items that are right: each row, and the skipped list as one more.
    score = (right + skipped_right) / (max(len(rows), len(expected_rows)) + 1)
    if problems:
        return result(False, problems[0], score=score, problems=problems)
    return result(True, f"all {len(rows)} rows and the skipped records match", rows=len(rows))
