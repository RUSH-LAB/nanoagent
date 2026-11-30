"""The benchmark-report verdict: 6 constraints, in order, on the answer key, the task, and the submitted rows.
The verdict is valid only when every one holds. Any failure among the first 5 (the answer key, the task and
the output's structure) scores 0; otherwise the score is the share of graded fields (10 a row: each method's
runs and three medians, speedup_pct and lsh_wins) equal to the ones the rules give.

The rules are applied here to the raw runs the answer key pinned, never read from the expected output it
carries (the answer-key constraint holds only when that output agrees with them)."""

from .checks import constraint, plain_rows, plain_runs, result, shape_problem, summary
from .pin import pin_problem
from .rules import METHODS, METRICS, MOST_NAMED, report

TEXT = {
    "answer-key": "The answer key pinned this task's dataset and min_runs, and its raw runs",
    "task-input": "The task names a known dataset and an int min_runs from 1 to 10",
    "echo": "The output echoes the task's dataset and min_runs",
    "form": "Rows are sorted by corpus_size, unique and from the log; every int is a non-negative int; nulls are consistent",
    "sizes": "There is one row for each corpus size in the log, and no other",
    "summary-exact": "Every row's 10 graded fields equal the ones the rules give",
}
ORDER = tuple(TEXT)
GATES = ORDER[:5]  # the answer key, the task and the output's structure: any failure scores 0
FIELDS = (*(f"{method}.{key}" for method in METHODS for key in ("runs", *METRICS)), "speedup_pct", "lsh_wins")


def named(items):
    """Up to MOST_NAMED items joined by "; ", and how many more."""
    shown = "; ".join(items[:MOST_NAMED])
    return shown + (f"; and {len(items) - MOST_NAMED} more" if len(items) > MOST_NAMED else "")


def shown(value):
    """A graded value as JSON writes it: null, true, false or the int."""
    if value is None:
        return "null"
    if type(value) is bool:
        return "true" if value else "false"
    return str(value)


def count_ok(value):
    return type(value) is int and value >= 0


def row_problems(row):
    """What is wrong with one submitted row on its own: an int that is not a non-negative int, a method
    with some metrics null and others not, or a speedup_pct or lsh_wins set while a method has no medians."""
    label = f"size {shown(row['corpus_size'])}"
    problems = []
    if not count_ok(row["corpus_size"]):
        problems.append(f"{label}: corpus_size is {row['corpus_size']!r}, not a non-negative int")
    nulled = []
    for method in METHODS:
        values = row[method]
        if not count_ok(values["runs"]):
            problems.append(f"{label}: {method}.runs is {values['runs']!r}, not a non-negative int")
        for metric in METRICS:
            if values[metric] is not None and not count_ok(values[metric]):
                problems.append(f"{label}: {method}.{metric} is {values[metric]!r}, not a non-negative int or null")
        missing = [metric for metric in METRICS if values[metric] is None]
        if missing and len(missing) < len(METRICS):
            problems.append(f"{label}: {method}'s metrics are partly null: {', '.join(missing)} null, the rest not")
        if missing:
            nulled.append(method)
    if row["speedup_pct"] is not None and not count_ok(row["speedup_pct"]):
        problems.append(f"{label}: speedup_pct is {row['speedup_pct']!r}, not a non-negative int or null")
    if type(row["lsh_wins"]) is not bool:
        problems.append(f"{label}: lsh_wins is {row['lsh_wins']!r}, not a bool")
    if nulled and row["speedup_pct"] is not None:
        problems.append(f"{label}: speedup_pct is {shown(row['speedup_pct'])}, but {nulled[0]}'s metrics are null")
    if nulled and row["lsh_wins"] is True:
        problems.append(f"{label}: lsh_wins is true, but {nulled[0]}'s metrics are null")
    return problems


def form_problems(log_sizes, rows):
    """What is wrong with the submitted rows' form, in words: order, repeats and sizes not in the log, then
    each row's own problems."""
    sizes = [row["corpus_size"] for row in rows]
    problems = []
    repeated = [size for size in dict.fromkeys(sizes) if sizes.count(size) > 1]
    if repeated:
        problems.append(f"size {shown(repeated[0])} has {sizes.count(repeated[0])} rows")
    unsorted = [index for index in range(len(sizes) - 1) if count_ok(sizes[index]) and count_ok(sizes[index + 1]) and sizes[index] > sizes[index + 1]]
    if unsorted:
        problems.append(f"rows are not sorted by corpus_size: {sizes[unsorted[0]]} comes before {sizes[unsorted[0] + 1]}")
    problems += [f"size {shown(size)} is not a corpus size in the log" for size in dict.fromkeys(sizes) if size not in log_sizes]
    for row in rows:
        problems += row_problems(row)
    return problems


def graded(row):
    """A row's 10 graded fields, {name: value}, in FIELDS order."""
    found = {f"{method}.{key}": row[method][key] for method in METHODS for key in ("runs", *METRICS)}
    return {**found, "speedup_pct": row["speedup_pct"], "lsh_wins": row["lsh_wins"]}


def mismatches(expected, submitted):
    """Each graded field of each expected row whose submitted value differs, by size then FIELDS order. A
    null never equals a value, and a bool never equals an int."""
    by_size = {row["corpus_size"]: graded(row) for row in submitted}
    found = []
    for row in expected:
        want, got = graded(row), by_size[row["corpus_size"]]
        for field in FIELDS:
            if (type(want[field]), want[field]) != (type(got[field]), got[field]):
                found.append({"corpus_size": row["corpus_size"], "field": field, "expected": want[field], "submitted": got[field]})
    return found


def described(mismatch):
    return f"size {mismatch['corpus_size']}: {mismatch['field']} expected {shown(mismatch['expected'])}, submitted {shown(mismatch['submitted'])}"


def verify_task(arguments, output, reference, workspace):
    """The verdict on a submitted BenchmarkOutput (see the module's docstring)."""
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
        put("answer-key", False, message="No answer key: pin_benchmark never pinned the log.")
    else:
        problem = pin_problem(arguments, reference)
        put("answer-key", problem is None, message=problem and problem[0].upper() + problem[1:])
    problem = shape_problem(arguments)
    put("task-input", problem is None, message=problem)

    # 3-5: the output's structure.
    want = {"dataset": arguments.dataset.value, "min_runs": arguments.min_runs}
    got = {"dataset": output.dataset.value, "min_runs": output.min_runs}
    wrong = [f"{key} {got[key]!r}" for key in want if (type(got[key]), got[key]) != (type(want[key]), want[key])]
    put("echo", not wrong, want, got, f"The output says {' and '.join(wrong)}: copy dataset and min_runs from the task")
    rows = plain_rows(output.rows)
    if hold("answer-key"):
        runs = plain_runs(reference.runs)
        log_sizes = sorted({run["corpus_size"] for run in runs})
        problems = form_problems(set(log_sizes), rows)
        put("form", not problems, None, problems or None, named(problems))
        submitted = sorted({row["corpus_size"] for row in rows if count_ok(row["corpus_size"])})
        missing = [size for size in log_sizes if size not in submitted]
        extra = [size for size in submitted if size not in log_sizes]
        parts = [f"{label} {', '.join(str(size) for size in sizes)}" for label, sizes in (("missing", missing), ("extra", extra)) if sizes]
        put("sizes", not parts, log_sizes, submitted, "; ".join(parts))
    else:
        skip("form", "answer-key")
        skip("sizes", "answer-key")

    # 6: the 10 graded fields of each row, recomputed from the pinned runs.
    if hold("answer-key", "task-input", "form", "sizes"):
        expected = report(runs, arguments.min_runs)
        found = mismatches(expected, rows)
        total = len(FIELDS) * len(expected)
        details.update(matched_fields=total - len(found), total_fields=total, mismatches=found)
        message = f"{len(found)} of {total} fields are wrong: {named([described(item) for item in found])}"
        put(
            "summary-exact",
            not found,
            {f"size {item['corpus_size']}: {item['field']}": item["expected"] for item in found},
            {f"size {item['corpus_size']}: {item['field']}": item["submitted"] for item in found},
            message,
        )
    else:
        skip("summary-exact", "answer-key", "task-input", "form", "sizes")

    constraints = [checks[identifier] for identifier in ORDER]
    if not all(checks[identifier]["ok"] is True for identifier in GATES):
        return result(False, summary(constraints), score=0.0, constraints=constraints, **details)
    if checks["summary-exact"]["ok"] is not True:
        score = details["matched_fields"] / details["total_fields"]
        return result(False, summary(constraints), score=score, constraints=constraints, **details)
    message = (
        f"All {len(ORDER)} checks hold: {details['total_fields']} fields in {len(expected)} rows for min_runs "
        f"{want['min_runs']}, on the {want['dataset']} dataset."
    )
    return result(True, message, score=1.0, constraints=constraints, **details)
