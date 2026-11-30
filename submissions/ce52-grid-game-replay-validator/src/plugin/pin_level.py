from slimconfig import build_output

from contract import PinOutput

from .common import load_grid, prior_runs, task_dict


def pin_level(value, workspace):
    task = task_dict(value)
    return build_output({"task": task, "grid": load_grid(task), "prior_runs": prior_runs(workspace)}, PinOutput)
