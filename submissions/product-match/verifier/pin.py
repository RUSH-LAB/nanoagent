"""pin_pairs: the answer key must come from the pinned file and have the batch's fixed shape."""

from . import rules
from .checks import constraint, failed, result


def key_constraints(batch, key):
    """The answer key's own checks: the pinned file, one entry per slot, distinct pairs, 2 + batch % 3 matches."""
    if key is None:
        return [constraint("answer-key", "The task has an answer key", False, "pinned", "missing")]
    slots = [entry.slot for entry in key.keys]
    ids = [entry.pair_id for entry in key.keys]
    matches = sum(entry.same for entry in key.keys)
    return [
        constraint("key-batch", "The answer key is for the task's batch", key.batch == batch, batch, key.batch),
        constraint(
            "key-source",
            "The answer key was read from the pinned gold standard file",
            key.source_sha256 == rules.SOURCE_SHA256,
            rules.SOURCE_SHA256,
            key.source_sha256,
        ),
        constraint("key-slots", "The answer key has one entry per slot, p01 to p10, in order", slots == rules.SLOTS),
        constraint(
            "key-pairs",
            "The answer key names 10 distinct gold standard pairs",
            len(set(ids)) == len(ids) and all(rules.PAIR_ID.match(pair_id) for pair_id in ids),
        ),
        constraint(
            "key-matches",
            "The batch holds 2 + batch % 3 same-product pairs",
            matches == rules.positives_in(batch),
            rules.positives_in(batch),
            matches,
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
