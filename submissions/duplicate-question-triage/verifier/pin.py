"""pin_answers: the answer key must come from the pinned snapshot and have the batch's fixed shape."""

from . import rules
from .checks import constraint, failed, result


def key_constraints(batch, key):
    """The answer key's own checks: right batch, pinned snapshot, q1 to q6 in order, five candidates each,
    answers that agree with where the original sits, and the fixed composition."""
    if key is None:
        return [constraint("answer-key", "The task has an answer key", False, "pinned", "missing")]
    positions = [entry.position for entry in key.keys]
    questions = [entry.question_id for entry in key.keys]
    candidates_ok = all(
        len(entry.candidate_ids) == 5
        and len(set(entry.candidate_ids)) == 5
        and entry.question_id not in entry.candidate_ids
        and entry.original_id != entry.question_id
        and entry.candidate_ids == rules.by_hash(entry.candidate_ids)
        and all(post_id > 0 for post_id in entry.candidate_ids)
        for entry in key.keys
    )
    agreeing = [entry.answer == rules.answer_for(entry.original_id, entry.candidate_ids) for entry in key.keys]
    answers = [entry.answer for entry in key.keys]
    return [
        constraint("key-batch", "The answer key is for the task's batch", key.batch == batch, batch, key.batch),
        constraint(
            "key-source",
            "The answer key was read from the pinned snapshot",
            key.snapshot_sha256 == rules.SNAPSHOT_SHA256,
            rules.SNAPSHOT_SHA256,
            key.snapshot_sha256,
        ),
        constraint(
            "key-questions",
            "The answer key has 6 distinct questions, q1 to q6, in the order of their SHA-256",
            positions == rules.POSITIONS
            and len(set(questions)) == len(questions)
            and questions == rules.by_hash(questions)
            and all(post_id > 0 for post_id in questions),
        ),
        constraint(
            "key-candidates",
            "Every question has 5 distinct candidates, other than itself, in the order of their SHA-256",
            candidates_ok,
        ),
        constraint(
            "key-answers",
            "Every answer is the slot of the question's original, or none when the original is not a candidate",
            all(agreeing),
            [],
            [entry.position.value for entry, ok in zip(key.keys, agreeing) if not ok],
        ),
        constraint(
            "key-composition",
            "The batch has exactly 2 none answers and no slot right for more than 2 questions",
            len(answers) == 6 and rules.composition_holds(answers),
            "2 none, each slot at most 2",
            sorted(choice.value for choice in answers),
        ),
    ]


def verify_input(value):
    if not rules.in_range(value.batch):
        return result(False, f"batch must be from 0 to {rules.BATCHES - 1}, not {value.batch}")
    return result(True, "the batch exists")


def verify_output(input_value, output_value, workspace):
    problems = failed(key_constraints(input_value.batch, output_value))
    if problems:
        return result(False, problems[0]["constraint"] + ": it does not hold", constraints=problems)
    return result(True, f"answer key for batch {input_value.batch} is pinned")
