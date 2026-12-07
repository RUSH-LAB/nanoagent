"""Check that this machine has what the course needs: a recent Python and a few command-line tools.

Run it with: python check_env.py [--quiet] [--no-color] [EXTRA_TOOL ...]
"""

import os
import platform
import shutil
import subprocess
import sys

REQUIRED = ("git", "uv", "make")
MIN_PYTHON = (3, 11)


def main(argv):
    extra = configure(argv)
    tick = progress()
    tick("checking Python")
    checks = [check_python()]
    tick("looking for tools")
    found, missing = find_tools(REQUIRED + tuple(extra))
    for name in sorted(found):
        checks.append(Check(name, True, found[name]))
    checks += [Check(name, False, "not found") for name in missing]
    for check in checks:
        say(str(check), always=not check.ok)
    failed = sum(not check.ok for check in checks)
    say(f"{len(checks) - failed} of {len(checks)} checks passed", always=True)
    return 1 if failed else 0


def configure(argv):
    global quiet, color
    quiet = "--quiet" in argv
    color = sys.stdout.isatty() and "--no-color" not in argv and "NO_COLOR" not in os.environ
    return [arg for arg in argv if not arg.startswith("--")]


def say(message, always=False):
    if always or not quiet:
        print(message)


class Check:
    def __init__(self, name, ok, path=""):
        self.name, self.ok, self.path = name, ok, path

    def version(self):
        return version(self.path) if self.ok and os.path.isabs(self.path) else ""

    def __str__(self):
        mark = paint("✓", 32) if self.ok else paint("✗", 31)
        return f"{mark} {self.name:<8} {self.path} {self.version()}".rstrip()


def paint(text, code):
    return f"\033[{code}m{text}\033[0m" if color else text


def check_python():
    current = sys.version_info[:2]
    detail = f"{platform.python_version()} at {sys.executable}"
    return Check("python", current >= MIN_PYTHON, detail)


def find_tools(names, path=None):
    path = path or os.environ.get("PATH", "")
    found = {name: where for name in names if (where := shutil.which(name, path=path))}
    missing = [name for name in names if name not in found]
    if where and " " in where:
        say(f"note: {where} has a space in its path, some makefiles break on that", always=True)
    return found, missing


def version(path, input=None):
    try:
        result = subprocess.run([path, "--version"], input=input, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired) as err:
        return f"(no version: {err})"
    lines = result.stdout.splitlines()
    return lines[0] if lines else ""


def progress():
    done = 0

    def tick(label):
        nonlocal done
        done += 1
        say(f"[{done}] {label}")

    return tick


quiet = color = False

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
