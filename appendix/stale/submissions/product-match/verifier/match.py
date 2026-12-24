"""match-pairs: the submitted matches against the gold standard's answer key.

The verdict is valid only when every pair is decided right. The score is Youden's J: the share of
same-product pairs found plus the share of different-product pairs left out, minus 1, floored at 0.
Answering every pair the same way, or at random, scores 0 in expectation, so only telling pairs
apart earns credit. Plain accuracy would give an agent that calls everything different 0.6 to 0.8.
"""

from . import rules
from .checks import constraint, failed, result
from .pin import key_constraints


def verify_task(arguments, output, reference, workspace):
    # Gates: a broken answer key or an answer to another batch is not compared at all.
    gates = key_constraints(arguments.batch, reference)
    gates.append(
        constraint(
            "same-batch",
            "The output answers the task's batch",
            output.batch == arguments.batch,
            arguments.batch,
            output.batch,
        )
    )
    broken = failed(gates)
    if broken:
        return result(False, broken[0]["constraint"] + ": it does not hold", score=0.0, constraints=gates)

    groups = (output.p01_p04, output.p05_p07, output.p08_p10)
    marked = {member.value for group in groups for member in group.same}
    chosen = {slot for slot in rules.SLOTS if slot.value in marked}
    truth = {entry.slot: entry.same for entry in reference.keys}
    found = [slot for slot in rules.SLOTS if truth[slot] and slot in chosen]
    missed = [slot for slot in rules.SLOTS if truth[slot] and slot not in chosen]
    false = [slot for slot in rules.SLOTS if not truth[slot] and slot in chosen]
    positives = len(found) + len(missed)
    negatives = len(rules.SLOTS) - positives
    youden = max(0.0, len(found) / positives + (negatives - len(false)) / negatives - 1.0)
    constraints = gates + [
        constraint(
            "matches-found",
            "Every same-product pair is marked same",
            not missed,
            [slot.value for slot in rules.SLOTS if truth[slot]],
            [slot.value for slot in found],
        ),
        constraint(
            "no-false-matches",
            "No different-product pair is marked same",
            not false,
            [],
            [slot.value for slot in false],
        ),
    ]
    right = len(rules.SLOTS) - len(missed) - len(false)
    plural = "match" if len(false) == 1 else "matches"
    message = f"{right} of 10 pairs right: found {len(found)} of {positives} matches, {len(false)} false {plural}"
    return result(
        not missed and not false,
        message,
        score=round(youden, 4),
        constraints=constraints,
        true_positives=len(found),
        false_negatives=len(missed),
        false_positives=len(false),
        true_negatives=negatives - len(false),
    )
