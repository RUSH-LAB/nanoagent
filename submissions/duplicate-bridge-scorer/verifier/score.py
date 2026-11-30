"""The score-board task's verdict: nine named checks on the submitted rows, their saved file and the answer key.

Each check is {id, ok, expected, actual, message}. The verdict is valid when all nine hold. Its score is 0
unless reference, echo, saved-file and file-matches hold; then it is the share of the board's n + 1 answer
items that are right: each table's row (table, ns_score, ns_mp and ew_mp all the answer key's, row by row)
and the top, over n + 1 or, when more rows than tables are submitted, rows + 1. Checks that need the answer
key are not checked (ok None) without one.
"""

from . import data, scoring
from .checks import (
    canonical,
    echo_problem,
    entry,
    listed,
    not_checked,
    number,
    plain_row,
    plain_scores,
    read_json,
    same_row,
    scores_path,
    summary,
)
from .checks import result as verdict_of
from .pin import reference_problems

GATES = ("reference", "echo", "saved-file", "file-matches")


def reference_check(problems):
    return entry("reference", not problems, listed(problems))


def echo_check(arguments, output):
    problem = echo_problem(output, arguments)
    expected = f"{arguments.session} board {arguments.board}"
    actual = f"{output.session} board {output.board}"
    return entry(
        "echo", problem is None, f"The submission is for another board: {problem}", expected=expected, actual=actual
    )


def saved_file(arguments, output, workspace):
    """(the check, the saved JSON or None)."""
    expected = scores_path(arguments)
    if output.path != expected:
        message = f"path is {output.path!r}, expected {expected}: submit the path save_scores returned"
        return entry("saved-file", False, message, expected=expected, actual=output.path), None
    saved, problem = read_json(workspace, expected)
    if problem is None and not isinstance(saved, dict):
        problem = f"{expected} does not hold a JSON object"
    if problem:
        message = f"{problem[0].upper()}{problem[1:]}: call save_scores and submit what it returns"
        return entry("saved-file", False, message, expected=expected, actual=output.path), None
    return entry("saved-file", True, "", expected=expected, actual=output.path), saved


def file_matches(output, saved):
    submitted = plain_scores(output)
    differ = sorted(
        key for key in set(submitted) | set(saved) if canonical(submitted.get(key)) != canonical(saved.get(key))
    )
    message = (
        f"The saved file differs from the submission in {', '.join(differ)}: submit exactly what save_scores returned"
    )
    return entry("file-matches", not differ, message, expected=[], actual=differ)


def tables_check(tables, rows):
    given = [row["table"] for row in rows]
    problems = [f"table {table} is missing" for table in tables if table not in given]
    problems += [f"table {table} did not play the board" for table in sorted(set(given) - set(tables))]
    problems += [
        f"table {table} appears {given.count(table)} times" for table in sorted(set(given)) if given.count(table) > 1
    ]
    if not problems and given != tables:
        problems.append(f"the rows are in the order {given}, not table order {tables}")
    rule = f"The rows must give each of the {len(tables)} tables that played the board once, in table order"
    return entry("tables", not problems, f"{rule}: {listed(problems)}", expected=tables, actual=given)


def top_check(tables, output):
    top = len(tables) - 1
    message = f"top is {output.top}, expected {top}: {len(tables)} tables played the board, and the top is tables - 1"
    return entry("top", output.top == top, message, expected=top, actual=output.top)


def by_table(rows):
    """Each table's first submitted row: a repeated table is the tables check's to report."""
    found = {}
    for row in rows:
        found.setdefault(row["table"], row)
    return found


def scores_check(rows, expected, lines):
    submitted = by_table(rows)
    problems = [
        f"table {row['table']}: ns_score {submitted[row['table']]['ns_score']} (expected {row['ns_score']}: {line})"
        for row, line in zip(expected, lines)
        if row["table"] in submitted and submitted[row["table"]]["ns_score"] != row["ns_score"]
    ]
    actual = [submitted[row["table"]]["ns_score"] for row in expected if row["table"] in submitted]
    message = f"A table's ns_score is not its Law 77 score: {listed(problems)}"
    return entry("ns-scores", not problems, message, expected=[row["ns_score"] for row in expected], actual=actual)


def matchpoints_check(rows, expected):
    submitted = by_table(rows)
    problems = []
    for row in expected:
        mine = submitted.get(row["table"])
        if mine is None or (mine["ns_mp"], mine["ew_mp"]) == (row["ns_mp"], row["ew_mp"]):
            continue
        problems.append(
            f"table {row['table']} (ns_score {row['ns_score']}): ns_mp {number(mine['ns_mp'])}"
            f" (expected {number(row['ns_mp'])}), ew_mp {number(mine['ew_mp'])} (expected {number(row['ew_mp'])})"
        )
    actual = [
        [submitted[row["table"]]["ns_mp"], submitted[row["table"]]["ew_mp"]]
        for row in expected
        if row["table"] in submitted
    ]
    message = f"A table's matchpoints are not the answer key's: {listed(problems)}"
    return entry(
        "matchpoints", not problems, message, expected=[[row["ns_mp"], row["ew_mp"]] for row in expected], actual=actual
    )


def sums_check(tables, rows):
    """Matchpoints add up, whatever the scores: ns_mp + ew_mp = top per row, and the ns_mp total n * top / 2."""
    count = len(tables)
    top = count - 1
    problems = [
        f"table {row['table']}: ns_mp + ew_mp = {number(row['ns_mp'] + row['ew_mp'])}, not top {top}"
        for row in rows
        if row["ns_mp"] + row["ew_mp"] != top
    ]
    total = sum(row["ns_mp"] for row in rows) + 0.0
    if total != count * top / 2:
        problems.append(f"the ns_mp add up to {number(total)}, not {count} x {top} / 2 = {number(count * top / 2)}")
    message = f"The matchpoints do not add up: {listed(problems)}"
    return entry("mp-sums", not problems, message, expected=count * top / 2, actual=total)


def verify_task(arguments, output, reference, workspace):
    """``output``: a contract ScoresOutput; ``reference``: the pinned PinnedScoresOutput, or None."""
    problems = reference_problems(arguments, reference)
    found = data.board(arguments.session, arguments.board)
    tables = data.tables(found) if found is not None else []
    rows = [plain_row(row) for row in output.rows]
    file_entry, saved = saved_file(arguments, output, workspace)
    if problems:
        keyed = [not_checked("ns-scores", "reference"), not_checked("matchpoints", "reference")]
        expected, lines = [], []
    else:
        # The verifier's own scoring of the bundled board, which reference_problems held the answer key to.
        expected, lines = scoring.expected(found["results"], found["vul"])
        keyed = [scores_check(rows, expected, lines), matchpoints_check(rows, expected)]
    if found is None:
        unknown = [entry(name, False, "The task names no bundled board") for name in ("tables", "top", "mp-sums")]
        shape, top, sums = unknown
    else:
        shape, top, sums = tables_check(tables, rows), top_check(tables, output), sums_check(tables, rows)
    entries = [
        reference_check(problems),
        echo_check(arguments, output),
        file_entry,
        file_matches(output, saved) if saved is not None else not_checked("file-matches", "saved-file"),
        shape,
        top,
        *keyed,
        sums,
    ]
    valid = all(one["ok"] is True for one in entries)
    gated = all(one["ok"] is True for one in entries if one["id"] in GATES)
    correct = sum(index < len(rows) and same_row(rows[index], row) for index, row in enumerate(expected))
    # An extra row is a wrong answer item too, so it counts against the score.
    items = max(len(expected), len(rows)) + 1
    score = (correct + (top["ok"] is True)) / items if gated and expected else 0.0
    details = {"checks": entries}
    if not problems:
        made_up = [f"t{row['table']} {line}" for row, line in zip(expected, lines)]
        details |= {"rows_correct": f"{correct}/{len(expected)}", "expected_rows": expected, "score_lines": made_up}
    if not valid:
        return verdict_of(False, summary(entries), score=score, **details)
    shown = ", ".join(f"t{row['table']} {row['ns_score']} {number(row['ns_mp'])}" for row in expected)
    success = (
        f"All {len(entries)} checks hold for {arguments.session} board {arguments.board} (dealer {found['dealer']},"
        f" vul {found['vul']}, {len(tables)} tables, top {len(tables) - 1}): {shown}"
    )
    return verdict_of(True, success, score=1.0, **details)
