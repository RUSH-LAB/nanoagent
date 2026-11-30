"""Local scripted smoke; does not call a model or a hosted runner."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from slimconfig import build_output, plain_output

import verifier
from contract import BookletInput, SaveInput

from .pin_document import pin_document
from .read_layout import read_layout
from .save_booklet import save_booklet


def main():
    with TemporaryDirectory(prefix="booklet-smoke-") as folder:
        workspace = Path(folder)
        task = build_output({"pages": ["p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8"]}, BookletInput)
        pin = pin_document(task, workspace)
        read = read_layout(task, workspace)
        sheets = [
            {"sheet": 1, "front_left": "p8", "front_right": "p1", "back_left": "p2", "back_right": "p7"},
            {"sheet": 2, "front_left": "p6", "front_right": "p3", "back_left": "p4", "back_right": "p5"},
        ]
        given = build_output({"run": read.run, "task": plain_output(task), "sheets": sheets}, SaveInput)
        output = save_booklet(given, workspace)
        verdict = verifier.verify_task("impose-booklet", task, output, pin, folder)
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
        print("PASS: local tools saved the expected booklet plan and the verifier accepted it. No model calls.")


if __name__ == "__main__":
    main()
