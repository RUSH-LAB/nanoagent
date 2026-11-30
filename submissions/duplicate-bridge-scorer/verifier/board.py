"""get_board: a known board, shown exactly as the bundled data holds it, with the rotation's dealer and
vulnerability."""

from . import data
from .checks import plain_result, result


def verify_input(value):
    problem = data.input_problem(value.session, value.board)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    found = data.board(input_value.session, input_value.board)
    if found is None:
        return result(False, data.input_problem(input_value.session, input_value.board))
    if (output_value.session, output_value.board) != (input_value.session, input_value.board):
        return result(False, "the output names another board than the input")
    shown = (output_value.dealer.value, output_value.vul.value)
    if shown != data.rotation(input_value.board) or shown != (found["dealer"], found["vul"]):
        return result(
            False,
            f"dealer {shown[0]} and vul {shown[1]} are not board {input_value.board}'s:"
            f" the rotation gives {' and '.join(data.rotation(input_value.board))}",
        )
    results = [plain_result(one) for one in output_value.results]
    if results != found["results"]:
        differing = sorted({one["t"] for one in results if one not in found["results"]})
        return result(False, "the results differ from the bundled data", differing_tables=differing)
    return result(True, f"{len(results)} results shown as the bundled data holds them", data_sha256=data.sha256())
