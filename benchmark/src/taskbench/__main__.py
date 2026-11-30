"""Module entry point: ``python -m taskbench helper <name> [args...]`` runs one of taskbench's
helpers (:mod:`taskbench.helpers`)."""

from __future__ import annotations

import sys


def main() -> int:
    if sys.argv[1:2] != ["helper"]:
        print("usage: python -m taskbench helper <name> [args...]", file=sys.stderr)
        return 2
    from taskbench.helpers import main as helper

    return helper(sys.argv[2:])


if __name__ == "__main__":
    raise SystemExit(main())
