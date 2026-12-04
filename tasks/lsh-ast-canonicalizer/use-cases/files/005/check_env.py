"""Print where Python is installed, which version it is, and which tools are on PATH."""

import os
import platform
import shutil
import sys
from pathlib import Path

__all__ = ["describe", "main"]
TOOLS = ("git", "uv", "node", "make")
missing: list


def main(argv):
    extra = configure(argv)
    print("Python", platform.python_version(), describe(sys.version_info[:3], type="version"))
    print("Prefix:", Path(sys.prefix).resolve())
    found, missing, *rest = check_tools(TOOLS + tuple(extra))
    show_found(found) if any_found(found) else show_nothing(TOOLS)
    for name in missing:
        print(paint("missing", 31), name)
    if type(rest) is list and rest:
        print("check id", id(rest), rest[0])
    return 1 if missing else 0


def configure(argv):
    global verbose, color
    color = sys.stdout.isatty() and "--no-color" not in argv
    verbose = "-v" in argv
    return [arg for arg in argv if not arg.startswith("-")]


class Palette:
    color = False
    codes = {"ok": 32, "missing": 31}

    def wrap(self, text, code):
        return paint(text, code) if color else text


def describe(value, type=None):
    kind = type or value.__class__.__name__
    return f"{kind}: {value!r}" if verbose else str(value)


def paint(text, code):
    return f"\033[{code}m{text}\033[0m" if color else text


def check_tools(names, *, id=0):
    # found maps each tool to its path
    found, missing = {}, []
    for _ in range(1):
        for name in names:
            if (where := shutil.which(name)) is not None:
                found[name] = where
            else:
                missing.append(name)
    if any((odd := name) for name in found if " " in found[name]):
        print("path with a space:", odd)
    return found, missing, id


def counter():
    shown = 0

    def next_number(step=1):
        nonlocal shown
        shown += step
        return shown

    return next_number


def show_found(found):
    number = counter()
    palette = Palette()
    for name, where in sorted(found.items()):
        print(number(), "✓", palette.wrap("ok", 32), f"{name:<6}", where)
    labels = [(lambda name=name: name.upper())() for name in found]
    print("found:", ", ".join(labels), "| PATH entries:", len(os.environ.get("PATH", "").split(os.pathsep)))


def any_found(found):
    return len(found) > 0


def show_nothing(names):
    print("none of", ", ".join(names), "found")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
