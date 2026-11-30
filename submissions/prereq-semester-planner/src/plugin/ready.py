from __future__ import annotations

from pathlib import Path

from contract import ReadyInput, ReadyOutput
from plugin.catalog import check_catalog_shape


def ready_courses(request: ReadyInput, workspace: Path) -> ReadyOutput:
    check_catalog_shape(request.courses)
    done = set(request.done)
    return ReadyOutput(
        ready=[c.code for c in request.courses if c.code not in done and set(c.prereqs) <= done]
    )
