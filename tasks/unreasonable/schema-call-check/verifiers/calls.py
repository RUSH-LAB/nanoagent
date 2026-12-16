"""What every schema-call-check verifier shares: the case's tools.json (tool definitions) and calls.jsonl (the model's
logged calls, arguments as the JSON text the model wrote), the student's rules (verifier/rules.py: read_object,
fits, judge, copied below without the messages), and the reply's one line per call checked."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


class Real:
    """A JSON number written with a fraction or an exponent (4.0, 1e1), kept exactly as written."""

    def __init__(self, text):
        self.text = text


def read_object(text):
    def pairs(items):
        keys = [key for key, _ in items]
        if len(set(keys)) != len(keys):
            raise ValueError("a key twice")
        return dict(items)

    return json.loads(text, parse_float=Real, object_pairs_hook=pairs)


def fits(value, kind):
    if kind == "string":
        return type(value) is str
    if kind == "integer":
        return type(value) is int
    if kind == "number":
        return type(value) in (int, Real)
    if kind == "boolean":
        return type(value) is bool
    return False


def judge(schema, arguments):
    """{(parameter, kind)} for every rule the call breaks."""
    found = set()
    properties = schema["properties"]
    for name, rule in properties.items():
        if name not in arguments:
            if name in schema["required"]:
                found.add((name, "MISSING_REQUIRED"))
            continue
        value, kind = arguments[name], rule["type"]
        if value is None:
            found.add((name, "WRONG_TYPE"))
        elif kind == "array":
            if type(value) is not list or any(not fits(item, rule["items"]["type"]) for item in value):
                found.add((name, "WRONG_TYPE"))
        elif not fits(value, kind):
            found.add((name, "WRONG_TYPE"))
        elif "enum" in rule and value not in rule["enum"]:
            found.add((name, "NOT_IN_ENUM"))
    for name in arguments:
        if name not in properties:
            found.add((name, "UNKNOWN_PARAMETER"))
    return found


def answer(case):
    """One line per logged call, in the log's order."""
    tools = {tool["name"]: read_object(json.dumps(tool["parameters"]))
             for tool in json.loads((FILES / case / "tools.json").read_text(encoding="utf-8"))}
    lines = []
    for text in (FILES / case / "calls.jsonl").read_text(encoding="utf-8").splitlines():
        call = json.loads(text)
        found = sorted(judge(tools[call["name"]], read_object(call["arguments"])))
        lines.append(f"{call['id']}: " + (", ".join(f"{name} {kind}" for name, kind in found) or "valid"))
    return lines


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every call's line is right"}
