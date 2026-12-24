from slimconfig import build_output, plain_output

from contract import CanvasOutput, ComposeInput, PinOutput, ReadOutput, SaveInput
from plugin.pin_canvas import pin_canvas
from plugin.read_layers import read_layers
from plugin.save_canvas import save_canvas

TASK = {"case_id": "tutorial", "order": "forward", "background": "."}
TUTORIAL = [list("BBB."), list("BRRR"), list("BRRR"), list("....")]


def start(workspace, task=None):
    value = build_output(task or TASK, ComposeInput)
    pin = build_output(plain_output(pin_canvas(value, workspace)), PinOutput)
    read = build_output(plain_output(read_layers(value, workspace)), ReadOutput)
    return value, pin, read


def paint(read):
    # Scripted stand-in used only in tests. Different from verifier's cell oracle.
    data = plain_output(read)
    grid = [[data["task"]["background"]] * data["width"] for _ in range(data["height"])]
    for layer in data["layers"]:
        for y in range(layer["y0"], layer["y1"]):
            for x in range(layer["x0"], layer["x1"]):
                grid[y][x] = layer["color"]
    return grid


def save(workspace, task, read, grid=None):
    proposal = build_output(
        {"run": read.run, "task": plain_output(task), "grid": paint(read) if grid is None else grid}, SaveInput
    )
    output = build_output(plain_output(save_canvas(proposal, workspace)), CanvasOutput)
    return proposal, output
