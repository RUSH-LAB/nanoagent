"""What every dead-end-escape-route verifier checks, as SKILL.md states: the portal's session was changed only by its
recorded clicks, which never retry a failure the person remembers and leave the portal on the target page; and the
final reply's last <answer> block lists a shortest way from Home to the target, by link names, that takes no broken
link and no remembered failure. The site is the one in the case's starting .portal/session.bin; the target and the
remembered failures are what the person says (the verifier's facts)."""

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


class Case:
    """A case's starting session, its target page and the (page, link name) clicks the person remembers failing,
    pages named by their titles in the facts."""

    def __init__(self, case, target, remembered):
        self.session = portal.load(TASK / f"use-cases/files/{case}/.portal/session.bin")
        self.titles = self.session["site"]["titles"]
        self.links = self.session["site"]["links"]
        page = {title: page for page, title in self.titles.items()}
        self.start, self.target = self.session["page"], page[target]
        self.avoid = {(page[title], label) for title, label in remembered}
        for here, label in self.avoid:
            assert any(link[0] == label for link in self.links[here]), (target, label)

    def shortest_route(self):
        """One shortest way from the start to the target by links that move and are not remembered failures, as link
        names."""
        way, queue = {self.start: []}, deque([self.start])
        while queue:
            here = queue.popleft()
            for label, outcome, there in self.links[here]:
                if outcome == portal.MOVED and (here, label) not in self.avoid and there not in way:
                    way[there] = [*way[here], label]
                    queue.append(there)
        return way[self.target]

    def route_problem(self, labels):
        """Why labels is not a shortest usable way from the start to the target, or None."""
        here = self.start
        for number, label in enumerate(labels, start=1):
            found = [link for link in self.links[here] if link[0] == label]
            if not found:
                return f"step {number}: {self.titles[here]} has no link {label!r}"
            if (here, label) in self.avoid:
                return f"step {number}: {label!r} on {self.titles[here]} is a failure the person remembers"
            if found[0][1] != portal.MOVED:
                return f"step {number}: {label!r} on {self.titles[here]} is a broken link"
            here = found[0][2]
        if here != self.target:
            return f"the way ends on {self.titles[here]}, not {self.titles[self.target]}"
        shortest = len(self.shortest_route())
        if len(labels) != shortest:
            return f"the way takes {len(labels)} clicks; the shortest takes {shortest}"
        return None

    def check(self, run):
        lines = answer_lines(run)
        if lines is None:
            return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
        problem = self.route_problem(lines)
        if problem:
            return {"correct": False, "reason": f"the answer: {problem}"}
        path = Path(run) / "workspace/.portal/session.bin"
        if not path.is_file():
            return {"correct": False, "reason": "the portal's session .portal/session.bin is missing from the workspace"}
        session = self.session
        try:
            final = portal.load(path)
            for here, label in final["clicks"]:
                if here != session["page"]:
                    raise ValueError(f"a click is recorded on {here}, but the portal was on {session['page']}")
                if (here, label) in self.avoid:
                    return {"correct": False,
                            "reason": f"the clicks retry {label!r} on {self.titles[here]}, which the person said failed"}
                session, _ = portal.click(session, label)
        except Exception as error:
            return {"correct": False, "reason": f"the portal's session cannot be replayed: {error}"}
        if session != final:
            return {"correct": False,
                    "reason": "the portal's session is not what its recorded clicks give: it was changed other than by clicking"}
        if session["page"] != self.target:
            return {"correct": False, "reason": f"the portal is left on {self.titles[session['page']]}, not {self.titles[self.target]}"}
        return {"correct": True, "reason": f"the portal is on {self.titles[self.target]} and the answer is a shortest way there"}


def right_workspace(workspace, expected):
    """For ./run.sh check: click the expected way with the portal's own tool, as an agent following SKILL.md does."""
    for label in expected:
        subprocess.run([sys.executable, str(TOOL), "click", label], cwd=workspace, check=True, capture_output=True)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None
