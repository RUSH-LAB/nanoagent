from __future__ import annotations

import json
from pathlib import Path

from slimconfig import plain_output

from contract import LockOutput, WriteLockInput


def write_lockfile(given: WriteLockInput, workspace: Path) -> LockOutput:
    relative = f"locks/{given.seed}.json"
    path = workspace / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plain_output(given), indent=2), encoding="utf-8")
    return LockOutput(given.seed, relative, given.pins)
