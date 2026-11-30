from pathlib import Path
from uuid import uuid4

from slimconfig import build_output

from contract import ReadOutput

from .common import load_scene, save_json, task_dict


def read_layers(value, workspace):
    task = task_dict(value)
    scene = load_scene(task)
    width, height = scene["width"], scene["height"]
    ordered = scene["layers"] if task["order"] == "forward" else list(reversed(scene["layers"]))
    layers = []
    for layer in ordered:
        layers.append(
            {
                "id": layer["id"],
                "color": layer["color"],
                "x0": max(0, min(width, layer["x"])),
                "x1": max(0, min(width, layer["x"] + layer["width"])),
                "y0": max(0, min(height, layer["y"])),
                "y1": max(0, min(height, layer["y"] + layer["height"])),
            }
        )
    run = uuid4().hex
    result = {"run": run, "task": task, "width": width, "height": height, "layers": layers}
    save_json(Path(workspace) / "canvases" / (run + ".read.json"), result)
    return build_output(result, ReadOutput)
