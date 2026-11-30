from slimconfig import build_output

from contract import PinOutput

from .common import prior_runs, task_dict


def pin_fragments(value, workspace):
    return build_output({"task": task_dict(value), "prior_runs": prior_runs(workspace)}, PinOutput)
