"""Scripted local smoke test; no model or external service."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from slimconfig import build_output, plain_output

import verifier
from contract import ComposeInput, SaveInput

from .pin_canvas import pin_canvas
from .read_layers import read_layers
from .save_canvas import save_canvas


def main():
    with TemporaryDirectory(prefix="pixel-smoke-") as folder:
        workspace = Path(folder)
        task = build_output({"case_id": "tutorial", "order": "forward", "background": "."}, ComposeInput)
        pin = pin_canvas(task, workspace)
        read = read_layers(task, workspace)
        grid = [list("BBB."), list("BRRR"), list("BRRR"), list("....")]
        proposal = build_output({"run": read.run, "task": plain_output(task), "grid": grid}, SaveInput)
        output = save_canvas(proposal, workspace)
        verdict = verifier.verify_task("compose-canvas", task, output, pin, folder)
        print(
            json.dumps(
                {
                    "kind": "scripted local smoke; no model",
                    "input": plain_output(task),
                    "artifact": plain_output(output),
                    "verdict": verdict,
                },
                indent=2,
            )
        )
        if not verdict["valid"]:
            raise SystemExit(1)
        print("PASS: local tools saved the expected pixel grid and the verifier accepted it. No model calls.")


if __name__ == "__main__":
    main()
