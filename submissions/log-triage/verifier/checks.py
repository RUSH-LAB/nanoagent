"""Checks shared by the tool verifiers. Pure functions of their arguments.

This is the one plugin whose answer the verifier cannot work out again: which fault a log shows
is a label, not a value derived from the lines, so there is nothing to recompute. What the
verifier can do is insist the reference is coherent before trusting it, and insist the submission
cites a line that is really in the log.
"""

MOST_LINES = 500
LONGEST_LINE = 500


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def lines_problem(lines, label):
    """What is wrong with ``lines`` as a log, or None."""
    if not lines:
        return f"{label} holds no lines"
    if len(lines) > MOST_LINES:
        return f"{label} holds {len(lines)} lines, more than the {MOST_LINES} allowed"
    for line in lines:
        if not line.strip():
            return f"{label} holds a blank line"
        if len(line) > LONGEST_LINE:
            return f"{label} holds a line of {len(line)} characters, over the {LONGEST_LINE} allowed"
    return None


def shortened(line, room=60):
    """A line as it reads in a message, cut short so a verdict stays readable."""
    line = line.strip()
    return line if len(line) <= room else line[: room - 1] + "…"
