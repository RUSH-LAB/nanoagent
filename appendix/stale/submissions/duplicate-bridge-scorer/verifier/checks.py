"""Verdict helpers shared by the verifier modules. Pure functions of their arguments and the files on disk."""

import json
import math
from pathlib import Path

MAX_FILE_BYTES = 1_000_000  # a saved board is under 1 KB
FOLDER = "scores"


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def plain(value):
    """``value`` as strict JSON can hold it: a NaN or infinite float as its text."""
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)
    if isinstance(value, list):
        return [plain(item) for item in value]
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    return value


def entry(identifier, ok, message, *, expected=None, actual=None):
    """One named check: ok is True (holds), False (fails) or None (not checked: a check it needs
    failed); message says why it fails or was not checked, "" when it holds."""
    return {
        "id": identifier,
        "ok": ok,
        "expected": plain(expected),
        "actual": plain(actual),
        "message": "" if ok is True else message,
    }


def not_checked(identifier, needs):
    return entry(identifier, None, f"Not checked: {needs} does not hold")


def summary(entries):
    """A failed verdict's message: the first failing check (else the first not checked), then how many more fail."""
    failed = [one for one in entries if one["ok"] is False]
    first = failed[0] if failed else next(one for one in entries if one["ok"] is not True)
    more = f" (+{len(failed) - 1} more failing)" if len(failed) > 1 else ""
    return f"{first['id']}: {first['message']}{more}"


def canonical(value):
    """``value`` as one JSON text, so 1, 1.0 and true never compare equal."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=True)


def number(value):
    """A score or matchpoint as a message shows it: 2.5, 3, -620, nan."""
    return f"{value:g}"


def listed(problems, most=3):
    """Up to ``most`` problems joined, then how many more."""
    shown = "; ".join(problems[:most])
    return shown + (f" (+{len(problems) - most} more)" if len(problems) > most else "")


def path_problem(relative):
    path = Path(relative)
    if not relative or path.is_absolute() or ".." in path.parts:
        return f"{relative!r} leaves the workspace: a path is relative to it, with no '..'"
    return None


def read_json(workspace, relative):
    """(the JSON in ``relative`` inside ``workspace``, None) or (None, why it cannot be read)."""
    problem = path_problem(relative)
    if problem:
        return None, problem
    try:
        root = Path(workspace).resolve()
        path = (root / relative).resolve()
        if not path.is_relative_to(root):
            return None, f"{relative} leads outside the workspace"
        if not path.is_file():
            return None, f"no file at {relative}"
        if path.stat().st_size > MAX_FILE_BYTES:
            return None, f"{relative} is over {MAX_FILE_BYTES} bytes"
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, RuntimeError):
        return None, f"{relative} cannot be read"
    except (ValueError, RecursionError):
        return None, f"{relative} is not UTF-8 JSON"


def scores_path(value):
    """Where the scores for a board (anything with session and board) are saved, relative to the workspace."""
    return f"{FOLDER}/{value.session}-board{value.board}.json"


def plain_row(row):
    return {"table": row.table, "ns_score": row.ns_score, "ns_mp": row.ns_mp, "ew_mp": row.ew_mp}


def plain_result(found):
    return {"t": found.t, "ns": found.ns, "ew": found.ew, "c": found.c, "by": found.by, "tk": found.tk}


def plain_scores(value):
    """A SaveScoresInput or ScoresOutput as save_scores writes it: every field but path."""
    return {
        "session": value.session,
        "board": value.board,
        "top": value.top,
        "rows": [plain_row(row) for row in value.rows],
    }


def same_row(mine, theirs):
    """Two plain rows agree: the same table, score and matchpoints (1.0 equals 1: they are numbers here)."""
    return all(mine[key] == theirs[key] for key in ("table", "ns_score", "ns_mp", "ew_mp"))


def echo_problem(value, given):
    """How ``value``'s session and board differ from ``given``'s, or None."""
    differ = [
        f"{name} {mine!r} (expected {theirs!r})"
        for name, mine, theirs in (("session", value.session, given.session), ("board", value.board, given.board))
        if mine != theirs
    ]
    return "it names " + ", ".join(differ) if differ else None
