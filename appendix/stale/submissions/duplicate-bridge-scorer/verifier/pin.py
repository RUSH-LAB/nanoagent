"""pin_board_scores, the answer key: its input names a board, and its rows must hold up against the bundled
data scored by the verifier itself (verifier/scoring.py) and the rotation written out in verifier/data.py."""

from . import data, scoring
from .checks import listed, plain_result, plain_row, result, same_row


def verify_input(value):
    problem = data.input_problem(value.session, value.board)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    problems = reference_problems(input_value, output_value)
    if problems:
        return result(False, problems[0], problems=problems)
    return result(True, "the answer key agrees with the bundled data", data_sha256=output_value.data_sha256)


def reference_problems(arguments, reference):
    """Every way ``reference`` (a PinnedScoresOutput, or None) is not the answer key of the task ``arguments``,
    checked against the bundled data and the verifier's own scoring; [] when it is."""
    if reference is None:
        return ["No reference: pin_board_scores did not run for this task"]
    problem = data.input_problem(arguments.session, arguments.board)
    if problem:
        return [f"The task cannot be scored: {problem}"]
    if (reference.session, reference.board) != (arguments.session, arguments.board):
        other = f"{reference.session} board {reference.board}, not {arguments.session} board {arguments.board}"
        return [f"The reference is for {other}"]
    if reference.data_sha256 != data.sha256():
        other = f"sha256 {reference.data_sha256}, the bundled file's is {data.sha256()}"
        return [f"The reference was pinned from other data ({other})"]
    found = data.board(arguments.session, arguments.board)
    dealer, vul = data.rotation(arguments.board)
    problems = []
    if (found["dealer"], found["vul"]) != (dealer, vul):
        problems.append(
            f"The bundled board {arguments.board} has dealer {found['dealer']} and vulnerability {found['vul']},"
            f" but the rotation gives {dealer} and {vul}"
        )
    if (reference.dealer.value, reference.vul.value) != (dealer, vul):
        problems.append(
            f"The reference gives dealer {reference.dealer.value} and vul {reference.vul.value},"
            f" but board {arguments.board} has {dealer} and {vul}"
        )
    if [plain_result(one) for one in reference.results] != found["results"]:
        problems.append("The reference's results are not the bundled board's")
    rows, _ = scoring.expected(found["results"], vul)
    if reference.top != len(rows) - 1:
        problems.append(f"The reference's top is {reference.top}, not {len(rows)} tables - 1 = {len(rows) - 1}")
    pinned = [plain_row(row) for row in reference.rows]
    if [row["table"] for row in pinned] != [row["table"] for row in rows]:
        problems.append("The reference's rows are not one per table that played the board, in table order")
    else:
        wrong = [
            f"table {mine['table']} {mine['ns_score']} {mine['ns_mp']}/{mine['ew_mp']}"
            f" (the verifier's {theirs['ns_score']} {theirs['ns_mp']}/{theirs['ew_mp']})"
            for mine, theirs in zip(pinned, rows)
            if not same_row(mine, theirs)
        ]
        if wrong:
            problems.append(f"The reference's rows differ from the verifier's own scoring: {listed(wrong)}")
    return problems
