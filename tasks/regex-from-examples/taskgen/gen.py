"""Build regex-from-examples: the student's regex engine (verifier/engine.py, its own dialect and automata) copied into
verifiers/, and per case the format a developer describes for a field, with the student's target pattern for it.
Checks every plausible near-miss pattern is told apart from the target.
Run from the worktree: <repo>/.venv/bin/python gen.py"""

import importlib
import json
import shutil
import sys
from pathlib import Path

TASK = "regex-from-examples"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/engine.py", OUT / "verifiers/engine.py")


def target(name):
    return json.loads((SUB / f"src/plugin/data/{name}.json").read_text(encoding="utf-8"))["target"]


CASES = {
    "001": ("octet", "I'm validating an IPv4 address one octet at a time in our form schema. Can you give me the pattern for a single octet? It's a whole number from 0 to 255 written without leading zeros, so 0 is fine but 00 and 007 aren't."),
    "002": ("time24", "Our store locator config has opening and closing time fields, and I need a validation pattern for them. Times are 24-hour HH:MM: exactly two digits for the hour from 00 to 23, a colon, then exactly two digits for the minutes from 00 to 59. So 09:05 and 23:59 are good, 7:45 and 24:00 are not."),
    "003": ("semver", "I need the pattern for the version field in our plugin manifest schema. Versions are MAJOR.MINOR.PATCH, three whole numbers separated by dots, and each number is either 0 or a number that doesn't start with 0. So 1.0.0 and 10.20.30 pass, 01.2.3 and v1.2.3 don't."),
    "004": ("price", "Could you write the validation pattern for the price column in our product import? A price is a dollar sign or a euro sign, then a whole number that doesn't start with 0 unless it is just 0, then optionally a dot and exactly two digits. For example $0, €12 and $1999.99 are fine, but $05, $5.5 and € 5 are not."),
    "005": ("hex_color", "Our theme settings take colours as CSS hex codes and I want the schema to reject typos. The value is a # followed by exactly 3 or exactly 6 hexadecimal digits, upper or lower case. What pattern should I put in?"),
}
# Patterns a hurried writer gives; each must differ from its case's target.
NEAR_MISSES = {
    "001": [r"\d|[1-9]\d|1\d\d|2[0-5]\d", r"[0-9]{1,3}", r"0|[1-9][0-9]?|1[0-9]{2}|2[0-4][0-9]|25[0-5]|00"],
    "002": [r"[0-2][0-9]:[0-5][0-9]", r"(?:[01]?[0-9]|2[0-3]):[0-5][0-9]", r"\d\d:\d\d"],
    "003": [r"\d+\.\d+\.\d+", r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){1,2}"],
    "004": [r"[$€]\d+(?:\.\d{2})?", r"[$€](?:0|[1-9]\d*)(?:\.\d{1,2})?", r"\$(?:0|[1-9]\d*)(?:\.\d\d)?"],
    "005": [r"#[0-9a-fA-F]{3,6}", r"#(?:[0-9a-f]{3}|[0-9a-f]{6})", r"#?(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})"],
}
VERIFIER = '''"""Use case {n} of regex-from-examples: the {name} format the message describes; TARGET is the student's pattern for it."""

from fields import check_pattern

TARGET = {target!r}
EXPECTED = [f"Pattern: {{TARGET}}"]


def check(run):
    return check_pattern(run, TARGET)
'''
for n, (name, prompt) in CASES.items():
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, name=name, target=target(name)), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py"}
    (OUT / "use-cases").mkdir(exist_ok=True)
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

sys.path.insert(0, str(OUT / "verifiers"))
fields = importlib.import_module("fields")
for n, (name, _) in CASES.items():
    assert fields.verdict(target(name), target(name))["correct"], n
    for wrong in NEAR_MISSES[n]:
        result = fields.verdict(wrong, target(name))
        print(n, f"{wrong:50}", result["reason"])
        assert not result["correct"], (n, wrong)
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
