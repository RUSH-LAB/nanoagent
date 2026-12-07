"""Writes tasks/triage-log-templates: python3 gen.py <repo>. Each case is one log from the student's seeded generator
(src/plugin/logs.py, log_lines), attached as the app's log. The verifier recomputes the answer with triage.py; this
script checks it against the student's own masking and window counts, and that each plausible mistake changes some
case's answer."""

import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/triage-log-templates"
OUT = REPO / "tasks/triage-log-templates"
HERE = Path(__file__).resolve().parent

CASES = {
    "001": {"seed": 4, "lines": 500, "name": "app.log",
            "prompt": "We had an incident on the checkout service around noon UTC on October 31 and I pulled the app "
                      "log for it, attached. Things were fine at the start and went bad partway through. Comparing the "
                      "first half of the log with the second half, which error grew the most?"},
    "002": {"seed": 9, "lines": 500, "name": "app.log",
            "prompt": "Pager went off and I grabbed the application log covering it (attached). Can you work out which "
                      "error message jumped the most between the first half and the second half of the log, and give "
                      "me its counts in each half?"},
    "003": {"seed": 14, "lines": 600, "name": "orders-incident.log",
            "prompt": "Writing up the postmortem for Saturday's order outage. The log export is attached. I'd like "
                      "the error that increased the most from the first half of the log to the second, with how many "
                      "times it shows up in each half."},
    "004": {"seed": 56, "lines": 999, "name": "app.log",
            "prompt": "Our on-call saw warehouse reservations failing. Here's the full app log from that window, "
                      "attached. Split it into a first and second half and tell me which error spiked, with its count "
                      "in each half."},
    "005": {"seed": 19, "lines": 600, "name": "prod.log",
            "prompt": "Customers say they stopped getting emails during the incident. The production log is attached. "
                      "Which error grew the most from the first half of the log to the second half, and how many times "
                      "does it appear in each?"},
}

VERIFIER = '''"""Verifier for triage-log-templates case {n}: the student's log for seed {seed}, {lines} lines (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("{n}", "{name}")


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "triage.py", OUT / "verifiers/triage.py")
sys.path[:0] = [str(OUT / "verifiers"), str(STUDENT), str(STUDENT / "src")]
import triage  # noqa: E402
from plugin.logs import log_lines  # noqa: E402
from verifier.checks import split_line, window_counts  # noqa: E402

for n, spec in CASES.items():
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    text = "\n".join(log_lines(spec["seed"], spec["lines"])) + "\n"
    (folder / spec["name"]).write_text(text, encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
            "files": {spec["name"]: f"use-cases/files/{n}/{spec['name']}"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, **spec), encoding="utf-8")
    got = triage.answer(n, spec["name"])
    entries = [split_line(line) for line in text.splitlines()]
    half = len(entries) // 2
    first, _ = window_counts(entries, 1, half)
    second, _ = window_counts(entries, half + 1, len(entries))
    errors = sorted(t for t in set(first) | set(second) if t.startswith("ERROR "))
    growth = {t: second.get(t, 0) - first.get(t, 0) for t in errors}
    top = [t for t in errors if growth[t] == max(growth.values())][0]
    assert got == [f"Template: {top}", f"First half: {first.get(top, 0)}", f"Second half: {second.get(top, 0)}"], (n, got)
    print(n, got)

RULES = {"string": triage.STRING_RULE, "uuid": triage.UUID_RULE, "ip": triage.IP_RULE, "hex0x": triage.PREFIXED_HEX_RULE,
         "hex8": triage.LONG_HEX_RULE}


def wrong(n, spec, *, skip=None, round_up=False):
    """The answer under one plausible mistake: a masking rule left out, or the midpoint rounded up."""
    marks = {"string": '"<STR>"', "uuid": "<UUID>", "ip": "<IP>", "hex0x": "<HEX>", "hex8": "<HEX>"}

    def mask(message):
        for key, rule in RULES.items():
            if key == skip:
                continue
            if key == "hex8":
                message = rule.sub(lambda m: "<HEX>" if any(c.isdigit() for c in m.group(0)) else m.group(0), message)
            else:
                message = rule.sub(marks[key], message)
        return " ".join("<NUM>" if re.search("[0-9]", t) else t for t in message.split())

    lines = []
    for line in (OUT / "use-cases/files" / n / spec["name"]).read_text().splitlines():
        _, level, service, message = line.split(" ", 3)
        lines.append(f"{level} {service} {mask(message)}")
    half = (len(lines) + 1) // 2 if round_up else len(lines) // 2
    first, second = Counter(lines[:half]), Counter(lines[half:])
    errors = sorted(t for t in set(first) | set(second) if t.startswith("ERROR "))
    score = {t: second[t] - first[t] for t in errors}
    top = min(errors, key=lambda t: (-score[t], t))
    return [f"Template: {top}", f"First half: {first[top]}", f"Second half: {second[top]}"]


for mistake in [{"skip": key} for key in RULES] + [{"round_up": True}]:
    changed = [n for n, spec in CASES.items() if wrong(n, spec, **mistake) != triage.answer(n, spec["name"])]
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
