"""The rater-agreement verdict: 6 constraints, in order, on the answer key, the task, and the submitted output.
The verdict is valid only when every one holds. Any failure among the first 5 (the answer key, the task and
the output's structure) scores 0; otherwise the score is the share of graded fields (complete_gaps, each
label's votes, kappa as a whole, and each gap's majority and unanimous) equal to the ones the rules give.

The rules are applied here to the raw table the answer key pinned, never read from the expected output it
carries (the answer-key constraint holds only when that output agrees with them)."""

import math

from .checks import constraint, plain_gaps, plain_result, result, shape_problem, summary
from .pin import pin_problem
from .rules import MOST_NAMED, agreement

TEXT = {
    "answer-key": "The answer key pinned this task's dataset and raters, and its raw table",
    "task-input": "The task names a known dataset and at least 2 distinct raters of its table, sorted ascending",
    "echo": "The output echoes the task's dataset and raters",
    "form": "label_totals follow the table's labels; counts are non-negative ints; kappa is null or has a positive denominator; majorities are labels; a unanimous gap has a majority",
    "gaps": "Every gap of the table appears exactly once, sorted by gap_id",
    "agreement-exact": "complete_gaps, every label's votes, kappa (in lowest terms), and every gap's majority and unanimous equal the ones the rules give",
}
ORDER = tuple(TEXT)
GATES = ORDER[:5]  # the answer key, the task and the output's structure: any failure scores 0


def named(items):
    """Up to MOST_NAMED items joined by "; ", and how many more."""
    shown = "; ".join(items[:MOST_NAMED])
    return shown + (f"; and {len(items) - MOST_NAMED} more" if len(items) > MOST_NAMED else "")


def shown(value):
    """A graded value as a person reads it: null, true, false, a fraction n/d, or the value."""
    if value is None:
        return "null"
    if type(value) is bool:
        return "true" if value else "false"
    if isinstance(value, dict):
        return f"{value['numerator']}/{value['denominator']}"
    return str(value)


def count_ok(value):
    return type(value) is int and value >= 0


def input_problem(arguments, reference):
    """What is wrong with the task, or None: its shape, then (when there is a pin to read the table's raters
    from) whether every selected rater is one."""
    problem = shape_problem(arguments)
    if problem or reference is None:
        return problem
    known = set(reference.table_raters)
    unknown = [rater for rater in arguments.raters if rater not in known]
    return f"raters: {unknown[0]!r} is not a rater of the table" if unknown else None


def kappa_problem(kappa):
    """What is wrong with a submitted kappa's form, or None: null, or int parts with a positive denominator.
    Lowest terms is graded, not gated: an unreduced but equal fraction loses only the kappa field."""
    if kappa is None:
        return None
    numerator, denominator = kappa["numerator"], kappa["denominator"]
    if type(numerator) is not int or type(denominator) is not int:
        return f"kappa's numerator and denominator must be ints, not {numerator!r} and {denominator!r}"
    if denominator <= 0:
        return f"kappa's denominator must be positive, not {denominator}"
    return None


def unreduced(expected, submitted):
    """Whether a submitted kappa equals the expected one but is not in lowest terms."""
    if expected is None or submitted is None or math.gcd(submitted["numerator"], submitted["denominator"]) == 1:
        return False
    return expected["numerator"] * submitted["denominator"] == submitted["numerator"] * expected["denominator"]


def form_problems(labels, submitted):
    """What is wrong with the submitted output's form, in words."""
    problems = []
    listed = [total["label"] for total in submitted["label_totals"]]
    if listed != labels:
        problems.append(f"label_totals must list {', '.join(labels)} in that order, not {', '.join(map(str, listed)) or 'nothing'}")
    if not count_ok(submitted["complete_gaps"]):
        problems.append(f"complete_gaps is {submitted['complete_gaps']!r}, not a non-negative int")
    problems += [f"{total['label']} votes is {total['votes']!r}, not a non-negative int" for total in submitted["label_totals"] if not count_ok(total["votes"])]
    problem = kappa_problem(submitted["kappa"])
    if problem:
        problems.append(problem)
    for gap in submitted["gaps"]:
        if gap["majority"] is not None and gap["majority"] not in labels:
            problems.append(f"{gap['gap_id']} majority {gap['majority']!r} is not a label of the table")
        if type(gap["unanimous"]) is not bool:
            problems.append(f"{gap['gap_id']} unanimous is {gap['unanimous']!r}, not a bool")
        elif gap["unanimous"] and gap["majority"] is None:
            problems.append(f"{gap['gap_id']} is unanimous but has no majority")
    return problems


def gap_problems(known, ids):
    """What is wrong with the submitted gap ids: a gap missing, unknown or repeated, or the order."""
    problems = [f"gap {gap_id!r} is missing" for gap_id in known if gap_id not in ids]
    problems += [f"gap {gap_id!r} is not a gap of the table" for gap_id in dict.fromkeys(ids) if gap_id not in known]
    problems += [f"gap {gap_id!r} is listed {ids.count(gap_id)} times" for gap_id in dict.fromkeys(ids) if ids.count(gap_id) > 1]
    if not problems and ids != sorted(ids):
        first = next(index for index in range(len(ids) - 1) if ids[index] > ids[index + 1])
        problems.append(f"gaps are not sorted by gap_id: {ids[first]!r} comes before {ids[first + 1]!r}")
    return problems


def graded(found):
    """An output's graded fields, {name: value}: complete_gaps, each label's votes, kappa, and each gap's
    majority and unanimous."""
    fields = {"complete_gaps": found["complete_gaps"]}
    fields |= {f"{total['label']} votes": total["votes"] for total in found["label_totals"]}
    fields["kappa"] = found["kappa"]
    for gap in found["gaps"]:
        fields[f"{gap['gap_id']} majority"] = gap["majority"]
        fields[f"{gap['gap_id']} unanimous"] = gap["unanimous"]
    return fields


def mismatches(expected, submitted):
    """Each graded field whose submitted value differs, in graded order. A null never equals a value, and a
    bool never equals an int."""
    want, got = graded(expected), graded(submitted)
    return [
        {"field": field, "expected": want[field], "submitted": got[field]}
        for field in want
        if (type(want[field]), want[field]) != (type(got[field]), got[field])
    ]


def described(mismatch):
    if mismatch["field"] == "kappa" and unreduced(mismatch["expected"], mismatch["submitted"]):
        return f"kappa not reduced: {shown(mismatch['submitted'])} = {shown(mismatch['expected'])}"
    return f"{mismatch['field']} expected {shown(mismatch['expected'])}, submitted {shown(mismatch['submitted'])}"


def verify_task(arguments, output, reference, workspace):
    """The verdict on a submitted AgreementOutput (see the module's docstring)."""
    checks = {}
    details = {}

    def put(identifier, ok, expected=None, actual=None, message=""):
        checks[identifier] = constraint(identifier, TEXT[identifier], ok, expected, actual, message)

    def skip(identifier, *needs):
        """Not checked: one of the checks it needs did not hold."""
        blocking = [need for need in needs if checks[need]["ok"] is not True]
        checks[identifier] = constraint(identifier, TEXT[identifier], None, message=f"Not checked: {' and '.join(blocking)} did not hold.")

    def hold(*identifiers):
        return all(checks[identifier]["ok"] is True for identifier in identifiers)

    # 1-2: the answer key and the task.
    if reference is None:
        put("answer-key", False, message="No answer key: pin_agreement never pinned the table.")
    else:
        problem = pin_problem(arguments, reference)
        put("answer-key", problem is None, message=problem and problem[0].upper() + problem[1:])
    problem = input_problem(arguments, reference)
    put("task-input", problem is None, message=problem)

    # 3-5: the output's structure.
    want = {"dataset": arguments.dataset.value, "raters": list(arguments.raters)}
    got = {"dataset": output.dataset.value, "raters": list(output.raters)}
    wrong = [f"{key} {got[key]!r}" for key in want if got[key] != want[key]]
    put("echo", not wrong, want, got, f"The output says {' and '.join(wrong)}: copy dataset and raters from the task")
    submitted = plain_result(output)
    if hold("answer-key"):
        labels = list(reference.labels)
        problems = form_problems(labels, submitted)
        put("form", not problems, None, problems or None, named(problems))
        known = [gap.gap_id for gap in reference.gaps]
        problems = gap_problems(known, [gap["gap_id"] for gap in submitted["gaps"]])
        put("gaps", not problems, None, problems or None, named(problems))
    else:
        skip("form", "answer-key")
        skip("gaps", "answer-key")

    # 6: every graded field, recomputed from the pinned table.
    if hold("answer-key", "task-input", "form", "gaps"):
        expected = agreement(labels, plain_gaps(reference.gaps), list(arguments.raters))
        found = mismatches(expected, submitted)
        total = len(graded(expected))
        details.update(matched_fields=total - len(found), total_fields=total, mismatches=found)
        message = f"{len(found)} of {total} fields are wrong: {named([described(item) for item in found])}"
        put(
            "agreement-exact",
            not found,
            {item["field"]: item["expected"] for item in found},
            {item["field"]: item["submitted"] for item in found},
            message,
        )
    else:
        skip("agreement-exact", "answer-key", "task-input", "form", "gaps")

    constraints = [checks[identifier] for identifier in ORDER]
    if not all(checks[identifier]["ok"] is True for identifier in GATES):
        return result(False, summary(constraints), score=0.0, constraints=constraints, **details)
    if checks["agreement-exact"]["ok"] is not True:
        score = details["matched_fields"] / details["total_fields"]
        return result(False, summary(constraints), score=score, constraints=constraints, **details)
    message = (
        f"All {len(ORDER)} checks hold: {details['total_fields']} fields, kappa {shown(expected['kappa'])} over "
        f"{expected['complete_gaps']} complete gaps for raters {', '.join(want['raters'])}, on the {want['dataset']} dataset."
    )
    return result(True, message, score=1.0, constraints=constraints, **details)
