"""The programs taskbench runs in processes of their own: ``taskbench helper <name> [args...]``.

:func:`command` starts a helper on this Python. :func:`readable` is what a sandbox
must let a helper read to start. ``benchmark/__main__.py`` sends ``helper`` here so a helper loads only taskbench's package and what it imports itself.

- ``verifier``: one plugin verifier function, run in the sandbox (taskbench.helpers.verifier);
- ``egress-bridge``: inside bwrap or an AppContainer, the sandbox's one port passed to its egress proxy
  (taskbench.helpers.egress_bridge);
- ``appcontainer``: on Windows, a command run in an AppContainer (taskbench.helpers.appcontainer).

The Python plugins run on is never this one but the host's ``plugin_python`` (taskbench.plugin.python).
"""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path

import taskbench

HELPERS = {
    "verifier": "taskbench.helpers.verifier",
    "egress-bridge": "taskbench.helpers.egress_bridge",
    "appcontainer": "taskbench.helpers.appcontainer",
}


def command(name: str, *args: str) -> list[str]:
    """The command that runs the helper ``name`` on ``args`` in a fresh process."""
    if name not in HELPERS:
        raise ValueError(f"no taskbench helper {name!r}")
    return [sys.executable, "-I", "-m", "taskbench", "helper", name, *args]


def readable() -> list[Path]:
    """What a helper reads to start: this Python, its environment and taskbench's code."""
    return sorted({Path(sys.base_prefix), Path(sys.prefix), Path(taskbench.__file__).resolve().parents[1]})


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in HELPERS:
        print(f"usage: taskbench helper {{{'|'.join(HELPERS)}}} [args...]", file=sys.stderr)
        return 2
    return import_module(HELPERS[argv[0]]).main(argv[1:])
