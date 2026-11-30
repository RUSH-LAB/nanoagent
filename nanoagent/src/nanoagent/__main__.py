"""Module entry point: ``python -m nanoagent helper <name> [args...]`` runs one of NanoAgent's
helpers (:mod:`nanoagent.helpers`)."""

from __future__ import annotations

import sys


def main() -> int:
    if sys.argv[1:2] != ["helper"]:
        print("usage: python -m nanoagent helper <name> [args...]", file=sys.stderr)
        return 2
    from nanoagent.helpers import main as helper

    return helper(sys.argv[2:])


if __name__ == "__main__":
    raise SystemExit(main())
