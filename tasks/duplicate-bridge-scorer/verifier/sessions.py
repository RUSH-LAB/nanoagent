"""list_sessions: it takes nothing, and must list every bundled session and board as the data holds them."""

from . import data
from .checks import result


def expected():
    return [
        {
            "id": session,
            "name": found["name"],
            "boards": [{"board": number, "tables": len(board["results"])} for number, board in found["boards"].items()],
        }
        for session, found in data.sessions().items()
    ]


def verify_input(value):
    return result(True, "list_sessions takes nothing")


def verify_output(input_value, output_value, workspace):
    listed = [
        {
            "id": session.id,
            "name": session.name,
            "boards": [{"board": board.board, "tables": board.tables} for board in session.boards],
        }
        for session in output_value.sessions
    ]
    if listed != expected():
        return result(False, "the sessions listed differ from the bundled data")
    return result(True, f"{len(listed)} sessions listed as the bundled data holds them", data_sha256=data.sha256())
