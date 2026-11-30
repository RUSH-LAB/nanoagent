from slimconfig import build_output

from contract import PinOutput

from .common import load_scene, prior_runs, task_dict


def pin_canvas(value, workspace):
    task = task_dict(value)
    return build_output({"task": task, "scene": load_scene(task), "prior_runs": prior_runs(workspace)}, PinOutput)
