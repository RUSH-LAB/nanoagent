import json
import re
from pathlib import Path

from slimconfig import build_output, plain_output

from contract import ReconstructionOutput

from .common import save_json, task_dict


def save_reconstruction(value, workspace):
    data = plain_output(value)
    task_dict(value.task)
    run = data["run"]
    if re.fullmatch(r"[0-9a-f]{32}", run) is None:
        raise ValueError("invalid run token")
    directory = Path(workspace) / "reconstructions"
    receipt = json.loads((directory / (run + ".read.json")).read_text(encoding="utf-8"))
    if receipt != {"run": run, "task": data["task"]}:
        raise ValueError("run belongs to a different task")
    # Serialize the proposal, never reconstruct fragments or correct a decision.
    # bytes() rejects non-byte values for a claimed complete file.
    binary = bytes(data["cells"]) if data["status"] == "complete" else None
    path = directory / (run + ".bin")
    if binary is not None:
        path.write_bytes(binary)
    else:
        path.unlink(missing_ok=True)
    save_json(directory / (run + ".json"), data)
    return build_output(data, ReconstructionOutput)
