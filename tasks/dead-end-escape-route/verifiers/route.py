"""What every dead-end-escape-route verifier checks, as SKILL.md states: the portal's session was changed only by its
recorded clicks, which never retry a failure the person remembers and leave the portal on the target page; and the
final reply's last <answer> block lists a shortest way from Home to the target, by link names, that takes no broken
link and no remembered failure. The site is portal.py's build_site, the student's simulated website."""

import importlib.util
import json
import re
import subprocess
import sys
from collections import deque
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/use-portal/tools/portal.py"
SPEC = importlib.util.spec_from_file_location("portal", TOOL)
portal = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(portal)


def starting(case):
    return portal.load(TASK / f"use-cases/files/{case}/.portal/session.bin")


def remembered(site):
    """The (page, link name) clicks the person remembers failing."""
    return {(page, site.actions[page][index].label) for page, index, _ in site.tried}


def shortest_route(site):
    """One shortest way from the start to the target by links that move and are not remembered failures, as link
    names (the student's shortest_steps, keeping the way)."""
    avoid = remembered(site)
    way, queue = {site.start: []}, deque([site.start])
    while queue:
        page = queue.popleft()
        for edge in site.actions[page]:
            if edge.outcome == portal.MOVED and (page, edge.label) not in avoid and edge.target not in way:
                way[edge.target] = [*way[page], edge.label]
                queue.append(edge.target)
    return way[site.target]


def expected_answer(case):
    return shortest_route(portal.build_site(starting(case)["seed"]))


def right_workspace(workspace, expected):
    """For ./run.sh check: click the expected way with the portal's own tool, as an agent following SKILL.md does."""
    for label in expected:
        subprocess.run([sys.executable, str(TOOL), "click", label], cwd=workspace, check=True, capture_output=True)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def route_problem(site, labels):
    """Why labels is not a shortest usable way from the start to the target, or None."""
    avoid, page = remembered(site), site.start
    for number, label in enumerate(labels, start=1):
        found = [edge for edge in site.actions[page] if edge.label == label]
        if not found:
            return f"step {number}: {site.titles[page]} has no link {label!r}"
        if (page, label) in avoid:
            return f"step {number}: {label!r} on {site.titles[page]} is a failure the person remembers"
        if found[0].outcome != portal.MOVED:
            return f"step {number}: {label!r} on {site.titles[page]} is a broken link"
        page = found[0].target
    if page != site.target:
        return f"the way ends on {site.titles[page]}, not {site.titles[site.target]}"
    shortest = len(shortest_route(site))
    if len(labels) != shortest:
        return f"the way takes {len(labels)} clicks; the shortest takes {shortest}"
    return None


def check_route(run, case):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    session = starting(case)
    site = portal.build_site(session["seed"])
    problem = route_problem(site, lines)
    if problem:
        return {"correct": False, "reason": f"the answer: {problem}"}
    path = Path(run) / "workspace/.portal/session.bin"
    if not path.is_file():
        return {"correct": False, "reason": "the portal's session .portal/session.bin is missing from the workspace"}
    try:
        final = portal.load(path)
        clicks = final["clicks"]
        for page, label in clicks:
            if page != session["page"]:
                raise ValueError(f"a click is recorded on {page}, but the portal was on {session['page']}")
            if (page, label) in remembered(site):
                return {"correct": False, "reason": f"the clicks retry {label!r} on {site.titles[page]}, which the person said failed"}
            session, _ = portal.click(session, label)
    except Exception as error:
        return {"correct": False, "reason": f"the portal's session cannot be replayed: {error}"}
    if session != final:
        return {"correct": False, "reason": "the portal's session is not what its recorded clicks give: it was changed other than by clicking"}
    if session["page"] != site.target:
        return {"correct": False, "reason": f"the portal is left on {site.titles[session['page']]}, not {site.titles[site.target]}"}
    return {"correct": True, "reason": f"the portal is on {site.titles[site.target]} and the answer is a shortest way there"}
