"""What every triage-log-templates verifier checks: the final reply's last <answer> block names the ERROR template
whose count grew most from the log's first half to its second, with both counts, as SKILL.md states. The masking
and the choice are the student's (submissions/triage-log-templates/verifier/checks.py, masked; verifier/spike.py,
verify_task)."""

import json
import re
from collections import Counter
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
HEX = "0-9a-fA-F"
STRING_RULE = re.compile('"[^"]*"')
UUID_RULE = re.compile("(?<![0-9A-Za-z_])" + "-".join(f"[{HEX}]{{{n}}}" for n in (8, 4, 4, 4, 12)) + "(?![0-9A-Za-z_])")
IP_RULE = re.compile(r"(?<![0-9A-Za-z_.])[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}(:[0-9]{1,5})?(?![0-9A-Za-z_.])")
PREFIXED_HEX_RULE = re.compile(f"(?<![0-9A-Za-z_])0[xX][{HEX}]+(?![0-9A-Za-z_])")
LONG_HEX_RULE = re.compile(f"(?<![0-9A-Za-z_])[{HEX}]{{8,}}(?![0-9A-Za-z_])")


def masked(message):
    message = STRING_RULE.sub('"<STR>"', message)
    message = UUID_RULE.sub("<UUID>", message)
    message = IP_RULE.sub("<IP>", message)
    message = PREFIXED_HEX_RULE.sub("<HEX>", message)
    message = LONG_HEX_RULE.sub(lambda m: "<HEX>" if any(c.isdigit() for c in m.group(0)) else m.group(0), message)
    return " ".join("<NUM>" if any(c in "0123456789" for c in token) else token for token in message.split())


def templates(case, name):
    """Each line's template: its level, its service and its masked message, the timestamp dropped."""
    found = []
    for line in (FILES / case / name).read_text(encoding="utf-8").splitlines():
        _, level, service, message = line.split(" ", 3)
        found.append(f"{level} {service} {masked(message)}")
    return found


def answer(case, name):
    """EXPECTED: the spiking template, then its first-half and second-half counts."""
    lines = templates(case, name)
    half = len(lines) // 2
    first, second = Counter(lines[:half]), Counter(lines[half:])
    errors = sorted(t for t in set(first) | set(second) if t.split(" ", 1)[0] == "ERROR")
    growth = {t: second[t] - first[t] for t in errors}
    top = min(errors, key=lambda t: (-growth[t], t))
    return [f"Template: {top}", f"First half: {first[top]}", f"Second half: {second[top]}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, expected):
    """Whether the answer's three lines are exactly the template and its counts."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in lines]
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got!r}"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
