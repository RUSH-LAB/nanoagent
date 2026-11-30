"""Checks shared by the tool verifiers: commits and versions parsed apart from the tools' regexes."""

from contract import Change, Level

LOWER = frozenset("abcdefghijklmnopqrstuvwxyz")
SCOPE = LOWER | frozenset("0123456789-")
DIGITS = frozenset("0123456789")
FOOTERS = ("BREAKING CHANGE: ", "BREAKING-CHANGE: ")
LEVELS = [Level.NONE, Level.PATCH, Level.MINOR, Level.MAJOR]


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def parse(message):
    """(type, scope, breaking, description) of a conventional commit, or None."""
    lines = message.split("\n")
    prefix, separator, description = lines[0].partition(": ")
    if not separator or not description or description[0].isspace():
        return None
    bang = prefix.endswith("!")
    if bang:
        prefix = prefix[:-1]
    scope = None
    if prefix.endswith(")"):
        prefix, opened, scope = prefix[:-1].partition("(")
        if not opened or not scope or not set(scope) <= SCOPE:
            return None
    if not prefix or not set(prefix) <= LOWER:
        return None
    breaking = bang or any(line.startswith(FOOTERS) for line in lines[1:])
    return prefix, scope, breaking, description


def change_of(parsed):
    if parsed is None:
        return Change.NOT_CONVENTIONAL
    kind, _, breaking, _ = parsed
    if breaking:
        return Change.BREAKING
    if kind == "feat":
        return Change.FEATURE
    if kind in ("fix", "perf"):
        return Change.FIX
    return Change.OTHER


def version(text):
    """(major, minor, patch), or None for anything but three plain numbers without leading zeros."""
    parts = text.split(".")
    if len(parts) != 3:
        return None
    for part in parts:
        if not part or not set(part) <= DIGITS or (len(part) > 1 and part[0] == "0"):
            return None
    return int(parts[0]), int(parts[1]), int(parts[2])


def raised(numbers, level):
    major, minor, patch = numbers
    after = {
        Level.MAJOR: (major + 1, 0, 0),
        Level.MINOR: (major, minor + 1, 0),
        Level.PATCH: (major, minor, patch + 1),
        Level.NONE: (major, minor, patch),
    }[level]
    return ".".join(str(number) for number in after)


def version_problem(text):
    return None if version(text) else f"{text!r} is not MAJOR.MINOR.PATCH without leading zeros, prefix or suffix"
