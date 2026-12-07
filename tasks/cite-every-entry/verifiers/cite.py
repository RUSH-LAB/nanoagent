"""What every cite-every-entry verifier checks, as SKILL.md states: the catalog's session was changed only by its
logged calls, and the final reply's last <answer> block holds, in listing order, every source the filter matches with
its four current values, each citing a logged list or get call that returned exactly that value for that source.

The catalog is tools/catalog.py, the student's mock catalog API; which sources match and their current values are its
matching(), the student's catalog_truth.
"""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/audit-data-catalog/tools/catalog.py"
SPEC = importlib.util.spec_from_file_location("catalog", TOOL)
catalog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(catalog)

FIELDS = ("access_method", "updated", "records", "version")
LINE = re.compile(r"(src-\d{3}): " + ", ".join(rf"{field} (\S+) \((call-\d{{4}})\)" for field in FIELDS))


def starting(case):
    return catalog.load(TASK / f"use-cases/files/{case}/.catalog/session.bin")


def wanted(filters):
    """The list call's filter from the case's facts: any of domains, formats, access_methods, licenses, updated_since."""
    return {**{key: [] for key in catalog.CHOICES}, "updated_since": 0, **filters}


def ideal(step, filters):
    """The calls SKILL.md describes, each made by step(tool, input) -> its log entry, waiting out the rate limit:
    every page of list, fresh for every listed source, get for each stale one. The answer's lines."""

    def make(tool, given):
        entry = step(tool, given)
        while "error" in entry and entry["error"].startswith("rate limited: wait "):
            step("wait", {"seconds": int(entry["error"].split()[3])})
            entry = step(tool, given)
        assert "response" in entry, entry
        return entry

    pages, cursor = [], None
    while True:
        entry = make("list_sources", {"filter": wanted(filters), "cursor": cursor})
        pages.append(entry)
        cursor = entry["response"]["next_cursor"]
        if cursor is None:
            break
    shown = [(entry["call_id"], source) for entry in pages for source in entry["response"]["sources"]]
    current = {}
    for start in range(0, len(shown), catalog.FRESH_BATCH):
        batch = [source["id"] for _, source in shown[start:start + catalog.FRESH_BATCH]]
        current |= {item["id"]: item["etag"] for item in make("check_fresh", {"ids": batch})["response"]["etags"]}
    lines = []
    for call_id, source in shown:
        if source["etag"] != current[source["id"]]:
            entry = make("get_source", {"id": source["id"]})
            call_id, source = entry["call_id"], entry["response"]["source"]
        lines.append(f"{source['id']}: " + ", ".join(f"{field} {source[field]} ({call_id})" for field in FIELDS))
    return lines


def expected_answer(case, filters):
    state = {"session": starting(case)}

    def step(tool, given):
        state["session"], entry = catalog.call(state["session"], tool, given)
        return entry

    return ideal(step, filters)


def right_workspace(workspace, filters):
    """For ./run.sh check: make the calls SKILL.md describes with the catalog's own tool, as an agent following it does."""
    def step(tool, given):
        if tool == "list_sources":
            flags = {"domains": "--domain", "formats": "--format", "access_methods": "--access", "licenses": "--license"}
            arguments = ["list", *[part for key, flag in flags.items() for value in given["filter"][key] for part in (flag, value)]]
            arguments += ["--since", str(given["filter"]["updated_since"])] + (["--cursor", given["cursor"]] if given["cursor"] else [])
        elif tool == "check_fresh":
            arguments = ["fresh", *given["ids"]]
        elif tool == "get_source":
            arguments = ["get", given["id"]]
        else:
            arguments = ["wait", str(given["seconds"])]
        subprocess.run([sys.executable, str(TOOL), *arguments], cwd=workspace, capture_output=True)
        return catalog.load(Path(workspace) / catalog.SESSION)["calls"][-1]

    ideal(step, filters)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_catalog(run, case, filters, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    path = Path(run) / "workspace" / catalog.SESSION
    if not path.is_file():
        return {"correct": False, "reason": "the catalog's session .catalog/session.bin is missing from the workspace"}
    session, final = starting(case), catalog.load(path)
    for logged in final["calls"]:
        session, entry = catalog.call(session, logged["tool"], logged["input"])
        if entry != logged:
            return {"correct": False, "reason": f"the catalog's log of {logged['call_id']} is not what that call gives"}
    if session != final:
        return {"correct": False, "reason": "the catalog's session was changed other than by its calls"}
    calls = {entry["call_id"]: entry for entry in final["calls"]}
    truth = catalog.matching(starting(case), wanted(filters))
    for number, source in enumerate(truth):
        line = lines[number] if number < len(lines) else None
        found = LINE.fullmatch(line) if line else None
        if not found or found.group(1) != source["id"]:
            return {"correct": False, "reason": f"answer line {number + 1} is {line!r}, not a line for {source['id']} such as {expected[number]!r}"}
        for index, field in enumerate(FIELDS):
            value, cited = found.group(2 + 2 * index), found.group(3 + 2 * index)
            if value != str(source[field]):
                return {"correct": False, "reason": f"the answer's line {line!r} gives {field} {value}, but {source['id']}'s current {field} is {source[field]}"}
            entry = calls.get(cited, {})
            given = entry.get("response", {})
            returned = [s for s in given.get("sources", [given.get("source")]) if s and s["id"] == source["id"]]
            if entry.get("tool") not in ("list_sources", "get_source") or not returned or str(returned[0][field]) != value:
                return {"correct": False, "reason": f"the answer's line {line!r} cites {cited} for {field}, but no list or get call {cited} returned {field} {value} for {source['id']}"}
    if len(lines) != len(truth):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, but {len(truth)} sources match: {lines[len(truth):]}"}
    return {"correct": True, "reason": f"all {len(truth)} matching sources are listed with current, rightly cited values"}
