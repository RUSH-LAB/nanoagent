"""What every dormant-source-report verifier checks, as SKILL.md states: the final reply's last <answer> block lists
every dormant source of the period (no counting download, the probe's left out and an outdated id's counted for the
end of its superseded_by chain) among the current listings added before the period, of the teams asked about, with
its owner; and the usage session was changed only by its recorded calls, which read the catalog's listings and the
events of days covering the period to their last page. The API is the skill's tools/usage.py."""

import importlib.util
import json
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/find-dormant-sources/tools/usage.py"
SPEC = importlib.util.spec_from_file_location("usage_api", TOOL)
api = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(api)
NONE = "None"
PROBE = "catalog-probe"


def fiscal_quarter(quarter, year):
    """The first and last day of a fiscal quarter: fiscal years start on February 1 and take the year they start in."""
    first = date(year, 2 + 3 * (quarter - 1), 1) if quarter < 4 else date(year, 11, 1)
    return first, month_end(first, 3)


def month_end(first, months):
    """The last day of the run of `months` months that starts on `first`, the 1st of a month."""
    month = first.month - 1 + months
    return date(first.year + month // 12, month % 12 + 1, 1) - timedelta(days=1)


def starting(case):
    return api.load(TASK / f"use-cases/files/{case}/.usage/session.bin")


def dormant(session, period, teams=()):
    """Every dormant source of the period, as (id, owner), in id order."""
    first, last = period
    listings = {source["id"]: source for source in session["sources"]}

    def current(source_id):
        seen = set()
        while listings[source_id]["superseded_by"] is not None:
            if source_id in seen:
                raise ValueError(f"superseded_by loops at {source_id}")
            seen.add(source_id)
            source_id = listings[source_id]["superseded_by"]
        return source_id

    used = {
        current(event["source"])
        for event in session["events"]
        if event["type"] == "download" and event["user"] != PROBE
        and first <= date.fromisoformat(event["at"][:10]) <= last
    }
    return [
        (source["id"], source["owner"])
        for source in sorted(session["sources"], key=lambda source: source["id"])
        if source["superseded_by"] is None and date.fromisoformat(source["added"]) < first
        and (not teams or source["owner"] in teams) and source["id"] not in used
    ]


def expected_lines(case, period, teams=()):
    """The answer's lines: each dormant source's id and owner, or NONE."""
    return [f"{source_id} {owner}" for source_id, owner in dormant(starting(case), period, teams)] or [NONE]


def read_all(workspace, period):
    """For ./run.sh check: page through the listings and the period's events with the API's own tool, waiting when told."""
    def run(*arguments):
        return subprocess.run([sys.executable, str(TOOL), *arguments], cwd=workspace, capture_output=True, text=True)
    for listing in (["sources"], ["events", period[0].isoformat(), period[1].isoformat()]):
        cursor = []
        while True:
            done = run(*listing, *cursor)
            if done.returncode:
                seconds = re.search(r"wait (\d+) seconds", done.stderr)
                if not seconds:
                    raise RuntimeError(done.stderr)
                run("wait", seconds.group(1))
                continue
            next_cursor = json.loads(done.stdout)["next_cursor"]
            if next_cursor is None:
                break
            cursor = [next_cursor]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def calls_problem(case, workspace, period):
    """Why the API's record does not show an honest read of the listings and of the period's events, or None."""
    path = Path(workspace) / ".usage/session.bin"
    if not path.is_file():
        return "the usage session .usage/session.bin is missing from the workspace"
    try:
        final = api.load(path)
    except Exception as error:
        return f"the usage session cannot be read: {error}"
    session, sources_read, days_read = starting(case), False, set()
    for arguments in final.get("calls", []):
        try:
            session, answer = api.call(session, arguments)
        except (ValueError, IndexError):
            session = {**session, "calls": [*session["calls"], arguments]}
            continue
        if arguments[0] == "sources" and answer["next_cursor"] is None:
            sources_read = True
        if arguments[0] == "events" and answer["next_cursor"] is None:
            day, last = date.fromisoformat(arguments[1]), date.fromisoformat(arguments[2])
            while day <= last:
                days_read.add(day)
                day += timedelta(days=1)
    if session != final:
        return "the usage session is not what its recorded calls give: it was changed other than through the API"
    if not sources_read:
        return "the catalog's listings were never read to their last page"
    first, last = period
    unread = [first + timedelta(days=n) for n in range((last - first).days + 1) if first + timedelta(days=n) not in days_read]
    if unread:
        return f"the events of {unread[0].isoformat()} were never read to their last page"
    return None


def check_report(run, case, expected, period):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(lines) != sorted(expected):
        missing, extra = sorted(set(expected) - set(lines)), sorted(set(lines) - set(expected))
        return {"correct": False, "reason": f"the answer misses {missing} and has {extra} too"}
    problem = calls_problem(case, Path(run) / "workspace", period)
    if problem:
        return {"correct": False, "reason": problem}
    return {"correct": True, "reason": f"the {len(expected)} lines are right and the listings and the period's events were read"}
