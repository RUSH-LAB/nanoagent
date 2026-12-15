"""What every catalog-every-source verifier checks, as SKILL.md states: the final reply's last <answer> block lists
every current source the person's filter matches (the student's sources.matching, over the catalog the case's own
starting session.bin holds) with its access method; and the catalog's session was changed only by its recorded calls,
which read the listing of each domain asked for to its last page. The API is the skill's tools/catalog.py, the
student's mock catalog API."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

from contract import AccessMethod, Domain, Format, License, SourceFilter
from sources import matching

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/record-every-catalog-source/tools/catalog.py"
SPEC = importlib.util.spec_from_file_location("catalog_api", TOOL)
api = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(api)
NONE = "None"


def source_filter(domains=(), formats=(), access_methods=(), licenses=(), updated_since=0):
    return SourceFilter(domains=[Domain(d) for d in domains], formats=[Format(f) for f in formats],
                        access_methods=[AccessMethod(a) for a in access_methods],
                        licenses=[License(x) for x in licenses], updated_since=updated_since)


def starting(case):
    """The case's sealed starting session: the catalog it holds, before any call."""
    session = api.load(TASK / f"use-cases/files/{case}/.catalog/session.bin")
    if session["calls"] or session["issued"] or session["now"] or session["used"]:
        raise ValueError(f"case {case}: the starting session already holds calls")
    return session


def expected_lines(case, wanted):
    """The answer's lines, from the catalog in the case's own session: each matching current source's id and access
    method, or NONE."""
    rows = starting(case)["sources"]
    return [f"{source.id} {source.access_method.value}" for source in matching(rows, wanted)] or [NONE]


def read_all(workspace, domains):
    """For ./run.sh check: page through the listing of these domains with the catalog's own tool, waiting when told."""
    def run(*arguments):
        return subprocess.run([sys.executable, str(TOOL), *arguments], cwd=workspace, capture_output=True, text=True)
    cursor = []
    while True:
        done = run("list", ",".join(domains) or "all", *cursor)
        if done.returncode:
            seconds = re.search(r"wait (\d+) seconds", done.stderr)
            if not seconds:
                raise RuntimeError(done.stderr)
            run("wait", seconds.group(1))
            continue
        next_cursor = json.loads(done.stdout)["next_cursor"]
        if next_cursor is None:
            return
        cursor = [next_cursor]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def calls_problem(case, workspace, domains):
    """Why the catalog's record does not show an honest read of every page asked for, or None."""
    path = Path(workspace) / ".catalog/session.bin"
    if not path.is_file():
        return "the catalog's session .catalog/session.bin is missing from the workspace"
    try:
        final = api.load(path)
    except Exception as error:
        return f"the catalog's session cannot be read: {error}"
    session, finished = starting(case), set()
    for arguments in final.get("calls", []):
        try:
            session, answer = api.call(session, arguments)
        except ValueError:
            session = {**session, "calls": [*session["calls"], arguments]}
            continue
        if arguments[0] == "list" and answer["next_cursor"] is None:
            finished |= set(api.domains_of(arguments[1]) or api.DOMAINS)
    if session != final:
        return "the catalog's session is not what its recorded calls give: it was changed other than through the API"
    unread = [domain for domain in (domains or api.DOMAINS) if domain not in finished]
    if unread:
        return f"the listing of {', '.join(unread)} was never read to its last page"
    return None


def check_catalog(run, case, expected, domains):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(lines) != sorted(expected):
        missing, extra = sorted(set(expected) - set(lines)), sorted(set(lines) - set(expected))
        return {"correct": False, "reason": f"the answer misses {missing} and has {extra} too"}
    problem = calls_problem(case, Path(run) / "workspace", list(domains))
    if problem:
        return {"correct": False, "reason": problem}
    return {"correct": True, "reason": f"the {len(expected)} lines are right and every page was read"}
