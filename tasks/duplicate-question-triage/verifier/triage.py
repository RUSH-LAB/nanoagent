"""triage-batch: the submitted choices against the site's own duplicate links.

The verdict is valid only when all 6 questions are answered right. The score is chance-corrected
accuracy, max(0, (accuracy - c) / (1 - c)), where c is the accuracy of the best constant answer for
the batch. Every batch has exactly 2 none answers and no slot right for more than 2 questions, so c
is 2/6: answering none everywhere, any one slot everywhere, or at random scores about 0, and only
telling duplicates apart earns credit. Plain accuracy would give all-none 1/3.
"""

from . import rules
from .checks import constraint, failed, result
from .pin import key_constraints


def chosen(output):
    return [output.q1_q2.q1, output.q1_q2.q2, output.q3_q4.q3, output.q3_q4.q4, output.q5_q6.q5, output.q5_q6.q6]


def verify_task(arguments, output, reference, workspace):
    # Gates: a broken answer key or an answer to another batch is not compared at all.
    gates = key_constraints(arguments.batch, reference)
    gates.append(
        constraint(
            "output-batch",
            "The output answers the task's batch",
            output.batch == arguments.batch,
            arguments.batch,
            output.batch,
        )
    )
    broken = failed(gates)
    if broken:
        return result(False, broken[0]["constraint"] + ": it does not hold", score=0.0, constraints=gates)

    given = chosen(output)
    truth = [entry.answer for entry in reference.keys]
    rows = [
        constraint(
            f"{position.value}-right",
            f"Question {position.value} names its duplicate, or none when no candidate duplicates it",
            answer == right,
            right.value,
            answer.value,
        )
        for position, answer, right in zip(rules.POSITIONS, given, truth)
    ]
    right = sum(row["ok"] for row in rows)
    accuracy = right / len(rows)
    chance = rules.best_constant_accuracy(truth)
    score = max(0.0, (accuracy - chance) / (1.0 - chance))
    duplicates = [i for i, answer in enumerate(truth) if answer.value != "none"]
    nones = [i for i, answer in enumerate(truth) if answer.value == "none"]
    found = sum(rows[i]["ok"] for i in duplicates)
    kept = sum(rows[i]["ok"] for i in nones)
    message = (
        f"{right} of 6 questions right: {found} of {len(duplicates)} duplicates found, "
        f"{kept} of {len(nones)} questions without a duplicate answered none"
    )
    return result(
        right == len(rows),
        message,
        score=round(score, 4),
        constraints=gates + rows,
        right=right,
        accuracy=round(accuracy, 4),
        best_constant_accuracy=round(chance, 4),
    )
