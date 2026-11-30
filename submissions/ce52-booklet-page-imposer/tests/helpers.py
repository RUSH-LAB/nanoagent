from slimconfig import build_output, plain_output

from contract import BookletInput, BookletOutput, PinOutput, ReadOutput, SaveInput
from plugin.pin_document import pin_document
from plugin.read_layout import read_layout
from plugin.save_booklet import save_booklet

TASK = {"pages": ["p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8"]}
EIGHT = [
    {"sheet": 1, "front_left": "p8", "front_right": "p1", "back_left": "p2", "back_right": "p7"},
    {"sheet": 2, "front_left": "p6", "front_right": "p3", "back_left": "p4", "back_right": "p5"},
]


def start(workspace, task=None):
    value = build_output(TASK if task is None else task, BookletInput)
    pin = build_output(plain_output(pin_document(value, workspace)), PinOutput)
    read = build_output(plain_output(read_layout(value, workspace)), ReadOutput)
    return value, pin, read


FIELDS = ["front_left", "front_right", "back_left", "back_right"]


def fold(padded):
    """Index-arithmetic fold, deliberately unlike the verifier's end-peeling."""
    n = len(padded)
    return [
        {
            "sheet": i + 1,
            "front_left": padded[n - 2 * i - 1],
            "front_right": padded[2 * i],
            "back_left": padded[2 * i + 1],
            "back_right": padded[n - 2 * i - 2],
        }
        for i in range(n // 4)
    ]


def assign(read):
    return fold(plain_output(read)["padded_pages"])


def save(workspace, task, read, sheets=None):
    given = build_output(
        {"run": read.run, "task": plain_output(task), "sheets": assign(read) if sheets is None else sheets}, SaveInput
    )
    made = build_output(plain_output(save_booklet(given, workspace)), BookletOutput)
    return given, made
