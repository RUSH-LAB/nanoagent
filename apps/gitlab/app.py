"""GitLab, through GitLab's own connector, the MCP server that is part of GitLab.

The tools (connector.json, 26 of its tools/list), what they return and their errors are those of app/services/mcp/ and
app/graphql/queries/mcp/ in https://gitlab.com/gitlab-org/gitlab at v19.7.0-ee, commit e550935b1397, its MIT part (see LICENSE); nothing is from ee/.
connector.json leaves out the icons and _meta. Answers are the text of its JSON; the REST objects of search, save_merge_request, list_branches and
list_pipelines have only the fields the data can fill, and GraphQL's leave out suggestions. What is not here is cut from the copied descriptions and
arguments, which are otherwise word for word: submit_review and Duo's review, epics, OKRs and other work items of a group, agent plans, forks,
to-dos, wikis, snippets, auto-merge, the conflicts facet, artifacts, search in groups and notes, notes of a commit, base64 and file modes in a commit,
last_commit_id, line_byte_offset, and the sorts by escalation, popularity, priority, severity, position and user. An epic's address is refused by name.

What GitLab itself does follows its documentation, under https://docs.gitlab.com/, read 2026-12-25:

  * user/permissions/: what Reporters, Developers, Maintainers and Owners may do; there are no Guests and Planners here. user/discussions/ and
    user/project/issues/confidential_issues/: who sees internal notes and confidential items, locked discussions, a reply makes a comment a thread,
    who may edit a comment;
  * user/project/repository/branches/protected/: the default branch is protected, where the project does not say otherwise, for Maintainers;
  * user/project/issues/managing_issues/: the closing pattern, in commits that reach the default branch, and in the title, description and
    commits of what is merged into it (closes_issues in app/models/merge_request.rb);
  * user/project/merge_requests/: drafts, commit_templates/, and that merging and deleting a branch moves the merge requests into it on to
    its target; approvals/settings/: an author cannot approve, and a new commit removes approvals; api/merge_requests/#merge-status;
  * user/project/labels/: of labels key::value a new one replaces that of the same key; an unknown label given to a merge request is made;
  * user/search/: basic search, by exact text in code with filename:, path: and extension:, all else newest first. Of a file only the
    first place is shown, as there; matching_lines, which GitLab does not have, says where the others are.

Where neither settles anything, the choice made here is this:

  * now is the start of the run's date, UTC, and whatever a call changes is dated so; the site is gitlab.com, with a Premium plan's scoped labels,
    several assignees and required approvals;
  * a search by words keeps what has the most of them, whatever their case, accents and endings, so that one odd word does not empty it;
  * no pipeline runs: a new commit has none, so that a project which requires one cannot merge it;
  * a merge is done at once, by a merge commit; merge and rebase settings, push rules and the web's hooks are not here;
  * of several reasons not to merge the first in the order of :meth:`GitLab.status` is told, that of app/models/merge_request.rb and
    app/services/merge_requests/mergeability/; missing approvals, which only ee/ has, come after unresolved threads;
  * a merge request all of whose commits reach its target another way is merged, by the account;
  * all merge requests into a deleted branch move on, not just four, and one whose source is deleted is closed;
  * an assignee or reviewer who cannot see the item is refused, where GitLab drops them in silence, as is a change that names nothing to change;
  * in the data, a merge into the default branch is still there, as it is not rewritten, and who approved or merged is still a Developer;
  * who has no role in a project cannot set more of a new issue than its texts and whether it is confidential, where GitLab may drop the rest;
  * a comment on a diff stays at the line numbers it was given; a merge request that a deleted branch would make another's twin is closed;
  * changes leave no system notes; a branch the merge should delete stays if it is protected or the account may not push to it;
  * a diff may group lines another way than git's, without the function's name after @@; only a file moved unchanged counts as renamed. Two
    sides that change neighbouring lines conflict. Of several merge bases the latest is taken;
  * a commit made here has a made-up SHA, and is by the account; an email address not in the data is the noreply one;
  * the wording of refusals about roles, protected branches and conflicts, and the cursors.

The data file: ``user``, the account's username; ``users``, {username: {id, name, email?, state?}}; and ``projects``, {path: {...}}, the path being
that of a group or user and the project's own (acme/shop). A group is no more than that: all roles, labels and milestones are the project's.
``visibility`` is private when left out, ``members`` {username: reporter, developer, maintainer or owner}, ``labels`` {title: {id, color?,
description?}}, and a milestone's state active. Every ``id`` is a whole number used once for its kind. Every time is UTC (2026-12-21T09:14:05Z) and not
after now. A project also has:

  * ``commits``, parents first: {sha, parents, author, at, message, files}, ``author`` a username or {name, email}, ``files`` what it changes from its
    first parent, {path: text, or {"size": n} for a binary file, or null for one deleted}; ``branches`` and ``tags``, {name: sha};
  * ``default_branch``; ``protected``, {branch: {push, merge}}, each developer, maintainer or none; and what a merge needs: ``approvals_required``,
    ``pipeline_must_succeed`` and ``threads_must_be_resolved``;
  * ``work_items``: ``type`` Issue, Incident, Task or Ticket, ``labels`` titles, ``milestone`` and ``parent`` ids, ``locked`` its discussion;
  * ``merge_requests``: closed or merged, one has ``head_sha`` and ``base_sha``, where its two branches were and had parted; merged, also ``merged_at``
    and ``merged_by``, and maybe ``merge_commit_sha``;
  * ``discussions`` of both: {id, notes, thread?, position?, resolved_by?}, ``thread`` one started to be resolved, notes oldest first, and
    ``position`` of a comment on the diff: {old_path, new_path, old_line?, new_line?}, the old line of a deleted one, the new of an added, or both;
  * ``pipelines``: {id, iid, sha, ref, status, source, created_at, updated_at, name?, jobs?}, a job's ``log`` a text.
"""

import base64
import fnmatch
import hashlib
import json
import re
from bisect import bisect_left
from collections.abc import Callable
from datetime import UTC, datetime
from urllib.parse import unquote, urlsplit

from apps import SMALL, App, ToolError, hits, problem, terms

SITE = "https://gitlab.com/"
ROLES = {"guest": 10, "planner": 15, "reporter": 20, "security_manager": 25, "developer": 30, "maintainer": 40, "owner": 50}
DEVELOPER = 30
STATUSES = "created waiting_for_resource preparing waiting_for_callback pending running success failed canceling canceled skipped manual scheduled".split()
ENDED = {"success", "failed", "canceled", "skipped", "manual"}
# A type's number and the widgets the tools here show or change; only a task has a parent.
WIDGETS = ["ASSIGNEES", "DESCRIPTION", "DEVELOPMENT", "HIERARCHY", "LABELS", "MILESTONE", "NOTES", "START_AND_DUE_DATE"]
KINDS = {"Issue": 1, "Incident": 2, "Task": 5, "Ticket": 9}
DRAFT = re.compile(r"\s*(\[draft\]|\(draft\)|draft:)", re.I)
QUICK = re.compile(r"^\s*/\w+", re.M)
REF = r"(?:([\w.-]+(?:/[\w.-]+)+)?#(\d{1,9})\b|https?://gitlab\.com/([\w./-]+?)/-/(?:issues|work_items)/(\d{1,9})\b)"
PLAIN = re.sub(r"\((?!\?)", "(?:", REF)
CLOSES = re.compile(rf"\b(?:[Cc]los(?:e[sd]?|ing)|[Ff]ix(?:e[sd]|ing)?|[Rr]esolv(?:e[sd]?|ing)|[Ii]mplement(?:s|ed|ing)?):? +(?:(?:issues? +)?{PLAIN}(?: *,? +and +| *,? *))+", re.A)
MENTION = re.compile(rf"(?<![\w/.-]){REF}", re.A)


def record(required: dict, **optional) -> dict:
    return {"type": "object", "required": list(required), "additionalProperties": False, "properties": required | optional}


def listed(item: dict) -> dict:
    return {"type": "array", "items": item}


def keyed(item: dict) -> dict:
    return {"type": "object", "additionalProperties": item}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


TEXT, YES, ID = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 1}
NAME = {"type": "string", "pattern": r"\S"}
TIME = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
DAY = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
SHA = {"type": "string", "pattern": "^[0-9a-f]{40}$"}
WHO, WHOLE = {"anyOf": [NAME, record({"name": NAME, "email": TEXT})]}, {"type": "integer", "minimum": 0}
MILESTONE = record({"id": ID, "iid": ID, "title": NAME}, description=TEXT, state=one("active", "closed"), start_date=DAY, due_date=DAY)
NOTE = record({"id": ID, "author": NAME, "body": TEXT, "created_at": TIME}, updated_at=TIME, internal=YES, system=YES)
POSITION = record({"old_path": NAME, "new_path": NAME}, old_line=ID, new_line=ID)
DISCUSSIONS = listed(record({"id": {"type": "string", "pattern": "^[0-9A-Za-z_-]+$"}, "notes": listed(NOTE) | {"minItems": 1}}, thread=YES, position=POSITION, resolved_by=NAME))
ITEM = {"description": TEXT, "assignees": listed(NAME), "labels": listed(NAME), "milestone": ID, "locked": YES, "closed_at": TIME, "discussions": DISCUSSIONS}
MADE = {"id": ID, "iid": ID, "title": NAME, "author": NAME, "created_at": TIME, "updated_at": TIME}
WORK = record(MADE | {"type": one(*KINDS), "state": one("opened", "closed")}, **ITEM, confidential=YES, start_date=DAY, due_date=DAY, parent=ID)
MERGING = {"squash": YES, "remove_source_branch": YES}
MERGE = record(
    MADE | {"state": one("opened", "closed", "merged"), "source_branch": NAME, "target_branch": NAME}, **ITEM, **MERGING, reviewers=listed(NAME), approved_by=listed(NAME),
    head_sha=SHA, base_sha=SHA, merged_at=TIME, merged_by=NAME, merge_commit_sha=SHA,
)
JOB = record({"id": ID, "name": NAME, "stage": NAME, "status": one(*STATUSES)}, allow_failure=YES, log=TEXT)
PIPELINE = record({"id": ID, "iid": ID, "sha": SHA, "ref": NAME, "status": one(*STATUSES), "source": NAME, "created_at": TIME, "updated_at": TIME}, name=TEXT, jobs=listed(JOB))
FILE = {"anyOf": [TEXT, {"type": "null"}, record({"size": WHOLE})]}
COMMIT = record({"sha": SHA, "parents": listed(SHA), "author": WHO, "at": TIME, "message": NAME, "files": keyed(FILE)})
LEVEL = one("developer", "maintainer", "none")
PROJECT = record(
    {"id": ID, "name": NAME, "default_branch": NAME, "commits": listed(COMMIT), "branches": keyed(SHA)}, visibility=one("private", "internal", "public"), description=TEXT, members=keyed(one("reporter", "developer", "maintainer", "owner")),
    labels=keyed(record({"id": ID}, color=TEXT, description=TEXT)), milestones=listed(MILESTONE), tags=keyed(SHA), archived=YES, protected=keyed(record({"push": LEVEL, "merge": LEVEL})),
    approvals_required=WHOLE, pipeline_must_succeed=YES, threads_must_be_resolved=YES, work_items=listed(WORK), merge_requests=listed(MERGE), pipelines=listed(PIPELINE),
)
DATA = record({"user": NAME, "users": keyed(record({"id": ID, "name": NAME}, email=TEXT, state=one("active", "blocked"))), "projects": keyed(PROJECT)})


def dumped(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def gid(kind: str, id) -> str:
    return f"gid://gitlab/{kind}/{id}"


def bare(id) -> str:
    return str(id).rsplit("/", 1)[-1]


def moment(name: str, text: str | None) -> datetime | None:
    """An argument's time, a day its start; None when it was not given."""
    try:
        found = text and datetime.fromisoformat(text.strip())
        return found and (found.astimezone(UTC) if found.tzinfo else found.replace(tzinfo=UTC))
    except (ValueError, OverflowError):
        raise ToolError(f"Validation error: {name} is invalid: {text[:60]!r} is not an ISO 8601 date or time, such as 2026-12-21 or 2026-12-21T09:00:00Z") from None


def at(time: str) -> datetime:
    return datetime.fromisoformat(time)


def bad_ref(name: str) -> bool:
    parts = name.split("/")
    return bool(re.search(r"[\x00-\x20\x7f~^:?*\[\\]|\.\.|@\{", name)) or name[:1] == "-" or name[-1:] == "." or name == "HEAD" or name.startswith(("refs/heads/", "refs/remotes/")) or any(not part or part[0] == "." or part.endswith(".lock") for part in parts)


def bad_path(path: str) -> bool:
    return bool(re.search(r"[\x00-\x1f\x7f]", path)) or any(part in ("", ".", "..") or part.lower() == ".git" for part in path.split("/"))


def lines(text: str) -> list[str]:
    return re.findall(r"[^\n]*\n|[^\n]+", text)


def edits(a: list[str], b: list[str]) -> list[tuple[int, int, int, int]]:
    """What turns ``a`` into ``b``, in order: a[start:end] becomes b[first:last]. It is what is left between the lines of a
    longest common subsequence (Hunt and Szymanski)."""
    low, high = 0, 0
    while low < min(len(a), len(b)) and a[low] == b[low]:
        low += 1
    while high < min(len(a), len(b)) - low and a[-1 - high] == b[-1 - high]:
        high += 1
    places: dict[str, list[int]] = {}
    for place in range(len(b) - high - 1, low - 1, -1):
        places.setdefault(b[place], []).append(place)
    # Too many lines alike to compare: the whole middle is one change.
    if sum(len(places.get(line, ())) for line in a[low:len(a) - high]) > 1_000_000:
        return [(low, len(a) - high, low, len(b) - high)]
    tails: list[int] = []
    chains: list[tuple] = []
    for left in range(low, len(a) - high):
        for right in places.get(a[left], ()):
            length = bisect_left(tails, right)
            tails[length:length + 1], chains[length:length + 1] = [right], [(left, right, chains[length - 1] if length else None)]
    matched, chain = [(len(a) - high, len(b) - high)], chains[-1] if chains else None
    while chain:
        matched.append(chain[:2])
        chain = chain[2]
    found, done = [], (low, low)
    for left, right in reversed(matched):
        if done != (left, right):
            found.append((done[0], left, done[1], right))
        done = (left + 1, right + 1)
    return slid(a, b, found)


def slid(a: list[str], b: list[str], found: list[tuple]) -> list[tuple]:
    """The same changes where git has them: lines only added or only removed among equal ones are joined with others of
    their kind that they reach, put next to a change of the other kind when they can be, and else as far down as they go."""
    out: list[tuple] = []
    ahead = found[::-1]
    while ahead:
        low, high, left, right = ahead.pop()
        above, below = out[-1] if out else (0, 0, 0, 0), ahead[-1] if ahead else (len(a), len(a), len(b), len(b))
        if low == high or left == right:
            body, first, last, other = (b, left, right, 0) if low == high else (a, low, high, 2)
            up = down = 0
            while low - up > above[1] and left - up > above[3] and body[first - up - 1] == body[last - up - 1]:
                up += 1
            if out and low - up == above[1] and above[other] == above[other + 1]:
                out.pop()
                ahead.append((above[0], high - up, above[2], right - up))
                continue
            while high + down < below[0] and right + down < below[2] and body[first + down] == body[last + down]:
                down += 1
            if ahead and high + down == below[0] and below[other] == below[other + 1]:
                ahead[-1] = (low + down, below[1], left + down, below[3])
                continue
            meets = high + down == below[0] and below[other] < below[other + 1]
            by = -up if low - up == above[1] and above[other] < above[other + 1] and not meets else down
            low, high, left, right = low + by, high + by, left + by, right + by
        if out and low == above[1]:
            low, left = above[0], above[2]
            out.pop()
        out.append((low, high, left, right))
    return out


def patch(old: str, new: str) -> tuple[int, int, str]:
    """How many lines are added and deleted, and the hunks, with three lines around each change."""
    a, b, hunks = lines(old), lines(new), []
    blocks = edits(a, b)
    for block in blocks:
        if hunks and block[0] - hunks[-1][-1][1] <= 6:
            hunks[-1].append(block)
        else:
            hunks.append([block])
    told = []
    for hunk in hunks:
        (i, _, k, _), (_, j, _, _) = hunk[0], hunk[-1]
        before = min(i, 3)
        i, k, after, body = i - before, k - before, min(len(a), j + 3), []
        done = i
        for start, end, first, last in hunk:
            body += [f" {line}" for line in a[done:start]] + [f"-{line}" for line in a[start:end]] + [f"+{line}" for line in b[first:last]]
            done = end
        body += [f" {line}" for line in a[done:after]]
        sizes = [sum(line[0] in marks for line in body) for marks in (" -", " +")]
        spans = [f"{start + bool(size)}" + (f",{size}" if size != 1 else "") for start, size in zip((i, k), sizes)]
        told += [f"@@ -{spans[0]} +{spans[1]} @@\n", *(line if line[-1] == "\n" else f"{line}\n\\ No newline at end of file\n" for line in body)]
    return sum(m - k for *_, k, m in blocks), sum(j - i for i, j, *_ in blocks), "".join(told)


def merged(base: str, ours: str, theirs: str) -> str | None:
    """``base`` with the changes of both sides, or None when they conflict."""
    a, sides = lines(base), (lines(ours), lines(theirs))
    changes = sorted((i, j, k, m, side) for side in (0, 1) for i, j, k, m in edits(a, sides[side]))
    clusters: list[tuple[int, int, list]] = []
    for change in changes:
        if clusters and change[0] <= clusters[-1][1]:
            low, high, held = clusters.pop()
            clusters.append((low, max(high, change[1]), [*held, change]))
        else:
            clusters.append((change[0], change[1], [change]))
    out, done = [], 0
    for low, high, held in clusters:
        versions = []
        for side in {change[4] for change in held}:
            version, seen = [], low
            for i, j, k, m, _ in (change for change in held if change[4] == side):
                version += a[seen:i] + sides[side][k:m]
                seen = j
            versions.append(version + a[seen:high])
        if len(versions) == 2 and versions[0] != versions[1]:
            return None
        out += a[done:low] + versions[0]
        done = high
    return "".join(out + a[done:])


def combined(base: dict, ours: dict, theirs: dict) -> dict | None:
    """The files of a merge, or None when it conflicts."""
    tree = {}
    for path in {**ours, **theirs}:
        was, one_side, other = base.get(path), ours.get(path), theirs.get(path)
        if one_side == other or other == was:
            found = one_side
        elif one_side == was:
            found = other
        else:
            found = merged(was or "", one_side, other) if isinstance(one_side, str) and isinstance(other, str) and isinstance(was, str | None) else None
            if found is None:
                return None
        if found is not None:
            tree[path] = found
    return None if clashes(tree) else tree


def folders(paths) -> set[str]:
    return {path[:end] for path in paths for end in (found.start() for found in re.finditer("/", path))}


def clashes(tree: dict) -> bool:
    return not folders(tree).isdisjoint(tree)


def compared(old: dict, new: dict) -> list[dict]:
    """The files that differ, by name, one that only moved as renamed."""
    gone, found = {path: old[path] for path in old if path not in new}, []
    for path in sorted(path for path in {**old, **new} if old.get(path) != new.get(path)):
        if path not in new:
            continue
        before = path if path in old else next((other for other, content in gone.items() if content == new[path] and content), None)
        gone.pop(before, None)
        found.append({"old": before or path, "new": path, "added": before is None, "deleted": False, "texts": (old.get(before), new[path])})
    found += [{"old": path, "new": path, "added": False, "deleted": True, "texts": (content, None)} for path, content in gone.items()]
    for change in found:
        # A binary file's lines are not counted.
        texts = [text or "" for text in change["texts"]]
        change["counts"] = patch(*texts) if all(isinstance(text, str) for text in texts) else (0, 0, "")
    return sorted(found, key=lambda change: change["new"])


def totals(changes: list[dict]) -> dict:
    added, deleted = (sum(change["counts"][at] for change in changes) for at in (0, 1))
    return {"additions": added, "deletions": deleted, "changes": added + deleted, "fileCount": len(changes)}


def stats(changes: list[dict]) -> list[dict]:
    return [{"path": change["new"], "additions": change["counts"][0], "deletions": change["counts"][1]} for change in changes]


def patches(changes: list[dict]) -> list[dict]:
    return [
        {"oldPath": change["old"], "newPath": change["new"], "aMode": "0" if change["added"] else "100644", "bMode": "0" if change["deleted"] else "100644", "newFile": change["added"],
         "renamedFile": change["old"] != change["new"], "deletedFile": change["deleted"], "collapsed": False, "tooLarge": False, "diff": change["counts"][2]}
        for change in changes
    ]


def paged(items: list, key: Callable, first: int | None = None, after: str | None = None, last: int | None = None, before: str | None = None, size: int = 20, whole: bool = False) -> dict:
    """A GraphQL connection: some of ``items``, and the cursors to go on from. ``whole``: with those to go back, too."""
    marks = [base64.b64encode(str(key(item)).encode()).decode() for item in items]
    for cursor in filter(None, (after, before)):
        if cursor not in marks:
            raise ToolError("Invalid cursor provided: it is not one of this list, or what it stood for is gone. Leave it out to start again")
    low, high = marks.index(after) + 1 if after else 0, marks.index(before) if before else len(items)
    if not first and (last or before and not after):
        low = max(low, high - (last or size))
    else:
        high = min(high, low + (first or size))
    info = {"hasNextPage": high < len(items)} | ({"hasPreviousPage": low > 0, "startCursor": marks[low] if low < high else None} if whole else {}) | {"endCursor": marks[high - 1] if low < high else None}
    return {"pageInfo": info, "nodes": items[low:high]}


def numbered(items: list, page: int = 1, per_page: int = 20) -> list:
    """A REST page, of 100 at most."""
    if page < 1 or per_page < 1:
        raise ToolError(f"{'page' if page < 1 else 'per_page'} does not have a valid value")
    return items[(page - 1) * min(per_page, 100):page * min(per_page, 100)]


def placed(position: dict | None) -> dict | None:
    return position and {"newPath": position["new_path"], "oldPath": position["old_path"], "newLine": position.get("new_line"), "oldLine": position.get("old_line")}


def by_id(item: dict) -> int:
    return item["id"]


def no_actions(text: str | None, field: str) -> None:
    if QUICK.search(text or ""):
        raise ToolError(f"Validation error: Quick actions (commands starting with /) are not allowed in {field}")


def replaced(text: str, old: str, new: str, where: str) -> str:
    count = text.count(old) if old else 0
    if count != 1:
        raise ToolError("old_str cannot be empty" if not old else f"old_str was not found in {where}: {old[:60]!r}" if not count else f"old_str is ambiguous in {where} ({count} matches found); provide more surrounding context: {old[:60]!r}")
    return text.replace(old, new)


class GitLab(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state = self.state
        self.now, self.me, self.users = f"{self.today}T00:00:00Z", state["user"], state["users"]
        self.projects = state["projects"]
        self.trees = getattr(self, "trees", {})

        def need(true, message: str) -> None:
            if not true:
                raise ValueError(message)

        need(self.me in self.users, f"user: {self.me} is not among the users")
        need(all(re.fullmatch(r"[\w.-]+(/[\w.-]+)*", path, re.ASCII) for path in [*self.users, *self.projects]) and not any("/" in name for name in self.users), "a path has characters GitLab does not allow")
        need(all("/" in path for path in self.projects) and len({path.casefold() for path in self.projects}) == len(self.projects), "a project's path is that of its group or user, / and its own, and no other's")
        work, merges = [], []
        for path, project in self.projects.items():
            work += [(path, item) for item in project.get("work_items", [])]
            merges += [(path, item) for item in project.get("merge_requests", [])]
            need(set(project.get("members", {})) <= set(self.users), f"{path}: a member is not among the users")
            for milestone in project.get("milestones", []):
                need(milestone.get("start_date", "") <= milestone.get("due_date", "9") and self.dated(milestone), f"{path}: a milestone ends before it begins")
            commits = {}
            for commit in project["commits"]:
                sha, parents = commit["sha"], commit["parents"]
                need(sha not in commits and set(parents) <= set(commits) and len(set(parents)) == len(parents), f"{path}, commit {sha}: it is there twice, or a parent is not before it")
                need(all(commits[parent]["at"] <= commit["at"] for parent in parents) and self.dated(commit), f"{path}, commit {sha}: it is older than a parent")
                need(isinstance(commit["author"], dict) or commit["author"] in self.users, f"{path}, commit {sha}: its author is not among the users")
                commits[sha] = commit
                if (path, sha) in self.trees:
                    continue
                before = self.trees[path, parents[0]] if parents else {}
                need(all(before.get(name) != content for name, content in commit["files"].items()), f"{path}, commit {sha}: a file is not changed by it, or one that is not there is deleted")
                tree = {name: content for name, content in (before | commit["files"]).items() if content is not None}
                need(not any(map(bad_path, commit["files"])) and not clashes(tree), f"{path}, commit {sha}: a path is not one git takes, or a file is where a folder is")
                self.trees[path, sha] = tree
            project_refs = {**project["branches"], **project.get("tags", {})}
            need(set(project_refs.values()) <= set(commits) and not any(map(bad_ref, project_refs)), f"{path}: a branch or tag has a bad name or no commit")
            need(project["default_branch"] in project["branches"] or not project["branches"] and not commits, f"{path}: the default branch is not among the branches")
            need(set(project.get("protected", {})) <= set(project["branches"]), f"{path}: a protected branch is not there")
            for pipeline in project.get("pipelines", []):
                failed = any(job["status"] == "failed" and not job.get("allow_failure") for job in pipeline.get("jobs", []))
                need(pipeline["sha"] in commits and self.dated(pipeline), f"{path}, pipeline {pipeline['id']}: its commit is not there")
                need(commits[pipeline["sha"]]["at"] <= pipeline["created_at"] <= pipeline["updated_at"], f"{path}, pipeline {pipeline['id']}: it is older than its commit, or updated before it was created")
                need(pipeline["status"] not in ("success", "failed") or all(job["status"] in ENDED for job in pipeline.get("jobs", [])), f"{path}, pipeline {pipeline['id']}: it has ended, and a job of it has not")
                need(not pipeline.get("jobs") or pipeline["status"] not in ("success", "failed") or failed == (pipeline["status"] == "failed"), f"{path}, pipeline {pipeline['id']}: its status is not what its jobs make it")
            kept = self.reached(path, project["branches"][project["default_branch"]]) if commits else set()
            pairs = [(item["source_branch"], item["target_branch"]) for item in project.get("merge_requests", []) if item["state"] == "opened"]
            need(len(set(pairs)) == len(pairs), f"{path}: two open merge requests have the same branches")
            for item in project.get("merge_requests", []):
                where, open_ = f"{path}!{item['iid']}", item["state"] == "opened"
                need(item["source_branch"] != item["target_branch"], f"{where}: its two branches are the same")
                need({"head_sha", "base_sha"} & set(item) == (set() if open_ else {"head_sha", "base_sha"}), f"{where}: head_sha and base_sha are for a closed or merged one, which needs them")
                need({"merged_at", "merged_by"} & set(item) == ({"merged_at", "merged_by"} if item["state"] == "merged" else set()), f"{where}: merged_at and merged_by are for a merged one, which needs them")
                need({item["source_branch"], item["target_branch"]} <= set(project["branches"]) or not open_, f"{where}: one of its branches is not there")
                need({item[key] for key in ("head_sha", "base_sha", "merge_commit_sha") if key in item} <= set(commits), f"{where}: a commit it names is not there")
                need(open_ or item["base_sha"] in self.reached(path, item["head_sha"]), f"{where}: base_sha is not in the history of head_sha")
                need("merge_commit_sha" not in item or item["state"] == "merged", f"{where}: only a merged one has a merge commit")
                if item["state"] == "merged" and item["target_branch"] == project["default_branch"]:
                    need(item.get("merge_commit_sha", item["head_sha"]) in kept and (item["head_sha"] in kept or item.get("squash")), f"{where}: it is merged, but its commits are not in {item['target_branch']}")
        self.items = {item["id"]: (path, item) for path, item in work}
        for path, item in work + merges:
            kind, where = "!" if "source_branch" in item else "#", ""
            where = f"{path}{kind}{item['iid']}"
            people = [item["author"], *item.get("assignees", []), *item.get("reviewers", []), *item.get("approved_by", []), *([item["merged_by"]] if "merged_by" in item else [])]
            notes = [note for discussion in item.get("discussions", []) for note in discussion["notes"]]
            need({*people, *(note["author"] for note in notes), *(one["resolved_by"] for one in item.get("discussions", []) if "resolved_by" in one)} <= set(self.users), f"{where}: someone in it is not among the users")
            need(all(len(set(item.get(key, []))) == len(item.get(key, [])) for key in ("assignees", "reviewers", "approved_by", "labels")), f"{where}: an assignee, reviewer, approver or label is there twice")
            need(all(self.may_see(path, item, name) for key in ("assignees", "reviewers") for name in item.get(key, [])), f"{where}: an assignee or reviewer has no access to it")
            need(all(self.role(path, name) >= DEVELOPER for name in people[1 + len(item.get("assignees", [])) + len(item.get("reviewers", [])):]) and item["author"] not in item.get("approved_by", []), f"{where}: who approved or merged it is no Developer, or approved their own")
            need(set(item.get("labels", [])) <= set(self.labels(path)), f"{where}: a label is not one of its project")
            need(self.scoped(item.get("labels", [])) == item.get("labels", []), f"{where}: two labels have the same scope")
            need("milestone" not in item or item["milestone"] in self.milestones(path), f"{where}: its milestone is not one of its project")
            need(("closed_at" in item) == (item["state"] == "closed"), f"{where}: closed_at is for a closed one, which needs it")
            need(self.dated(item) and item["created_at"] <= min([item["updated_at"], *(item[key] for key in ("closed_at", "merged_at") if key in item)]), f"{where}: it was updated, closed or merged before it was created")
            need(item["updated_at"] >= max([item.get("closed_at", ""), item.get("merged_at", ""), *(note.get("updated_at", note["created_at"]) for note in notes)]), f"{where}: it was closed, merged or commented on after updated_at")
            need(item.get("start_date", "") <= item.get("due_date", "9") and (item.get("type") != "Incident" or not {"start_date", "due_date"} & set(item)), f"{where}: it is due before it starts, or is an incident, which has no dates")
            above = self.items.get(item.get("parent"))
            need("parent" not in item or item["type"] == "Task" and above and above[1]["type"] != "Task", f"{where}: only a task has a parent, which is no task")
            for discussion in item.get("discussions", []):
                times = [note["created_at"] for note in discussion["notes"]]
                need(all(map(self.dated, discussion["notes"])) and [item["created_at"], *times] == sorted([item["created_at"], *times]), f"{where}: the notes of discussion {discussion['id']} are not in order, or before it")
                need(all(note.get("updated_at", note["created_at"]) >= note["created_at"] for note in discussion["notes"]), f"{where}: a note of discussion {discussion['id']} was updated before it was written")
                need("position" not in discussion or "source_branch" in item and {"old_line", "new_line"} & set(discussion["position"]), f"{where}: discussion {discussion['id']} has a position, but no line, or is not of a merge request")
                need("resolved_by" not in discussion or self.resolvable(discussion), f"{where}: discussion {discussion['id']} is resolved, but is a comment and no thread")
        kinds = {
            "users": self.users.values(), "projects": self.projects.values(), "labels": [label for space in self.projects.values() for label in space.get("labels", {}).values()],
            "milestones": [one for space in self.projects.values() for one in space.get("milestones", [])], "work items": [item for _, item in work], "merge requests": [item for _, item in merges],
            "notes": [note for _, item in work + merges for one in item.get("discussions", []) for note in one["notes"]], "discussions": [one for _, item in work + merges for one in item.get("discussions", [])],
            "pipelines": (pipelines := [one for project in self.projects.values() for one in project.get("pipelines", [])]), "jobs": [job for one in pipelines for job in one.get("jobs", [])],
        }
        for kind, things in kinds.items():
            ids = [thing["id"] for thing in things]
            need(len(set(ids)) == len(ids), f"two {kind} have the same id")
        for path, project in self.projects.items():
            for kind in ("work_items", "merge_requests", "pipelines", "milestones"):
                need(len({thing["iid"] for thing in project.get(kind, [])}) == len(project.get(kind, [])), f"{path}: two of the {kind} have the same iid")
        # New ids are above all there are.
        self.top = max(id for kind, things in kinds.items() if kind != "discussions" for id in [0, *map(by_id, things)])

    def dated(self, thing: dict) -> bool:
        """A ValueError when one of its times is no time or after now; else True."""
        for key, value in thing.items():
            if key in ("at", "start_date", "due_date") or key.endswith("_at"):
                datetime.fromisoformat(value)
                if key not in ("start_date", "due_date") and value > self.now:
                    raise ValueError(f"{thing.get('title') or thing.get('id') or thing.get('sha')}: {key} is after the start of the run's date")
        return True

    # Who and where

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The server takes an empty text, null, and 0 for an id or a page as not given."""
        known = tool["inputSchema"]["properties"]

        def empty(key: str, value) -> bool:
            return value in (None, "") or type(value) is int and (value <= 0 and re.search(r"(^|_)i?id$", key) and not (tool["name"] == "save_merge_request" and key == "milestone_id") or value == 0 and known.get(key, {}).get("minimum", 0) >= 1)

        return {key: value for key, value in arguments.items() if not empty(key, value)}

    def role(self, path: str, user: str | None = None) -> int:
        user = user or self.me
        return 50 if path.startswith(f"{user}/") else ROLES.get(self.projects[path].get("members", {}).get(user), 0)

    def sees(self, path: str, user: str | None = None) -> bool:
        return self.projects[path].get("visibility", "private") != "private" or self.role(path, user) > 0

    def may_see(self, path: str, item: dict, user: str | None = None) -> bool:
        user = user or self.me
        return self.sees(path, user) and (not item.get("confidential") or self.role(path, user) > 0 or user in (item["author"], *item.get("assignees", [])))

    def space(self, kind: str, id: str) -> str:
        """The path of the project with this id or path, or of a group that has projects."""
        wanted = unquote(id).strip("/").casefold()
        groups = {path[:len(wanted)] for path in self.projects if path.casefold().startswith(f"{wanted}/") and self.sees(path)}
        path = next(iter(groups), None) if kind == "group" else next((path for path, space in self.projects.items() if wanted in (path.casefold(), str(space["id"])) and self.sees(path)), None)
        if path is None:
            raise ToolError(f"Tool execution failed: {kind.capitalize()} '{id[:200]}' not found or inaccessible")
        return path

    def address(self, url: str) -> str:
        try:
            parts = urlsplit(url.strip())
        except ValueError:
            parts = None
        if not parts or parts.scheme not in ("http", "https"):
            raise ToolError(f"Validation error: Invalid URL format: {url[:200]}")
        return unquote(parts.path).strip("/")

    def parent(self, url: str | None = None, project_id: str | None = None, group_id: str | None = None, groups: bool = True) -> tuple[str, str]:
        """project or group, and its path, from the one of these that is given."""
        if sum(map(bool, (url, project_id, group_id))) != 1:
            raise ToolError(f"Validation error: Provide exactly one of: url{', project_id, or group_id' if groups else ' or project_id'}")
        if url:
            path = self.address(url).split("/-/")[0].removesuffix("/-")
            kind = "group" if path.startswith("groups/") or path.casefold() not in map(str.casefold, self.projects) and any(other.casefold().startswith(f"{path.casefold()}/") for other in self.projects) else "project"
            if kind == "group" and not groups:
                raise ToolError("Validation error: URL must identify a project")
            return kind, self.space(kind, path.removeprefix("groups/"))
        return ("project", self.space("project", project_id)) if project_id else ("group", self.space("group", group_id))

    def project(self, url: str | None = None, project_id: str | None = None) -> str:
        return self.parent(url, project_id, groups=False)[1]

    def within(self, kind: str, path: str) -> list[str]:
        """The projects a list in this place is about, of those the account sees; none given, all."""
        return [other for other in self.projects if (other == path if kind == "project" else other.startswith(f"{path}/") if path else True) and self.sees(other)]

    def allowed(self, path: str, need: int, what: str) -> None:
        if self.projects[path].get("archived"):
            raise ToolError(f"Tool execution failed: {path} is archived, and read-only")
        if self.role(path) < need:
            raise ToolError(f"Tool execution failed: 403 Forbidden: you need at least the {next(name for name, level in ROLES.items() if level == need).capitalize()} role in {path} to {what}")

    def target(self, url: str | None, project_id: str | None, merge_request_iid: int | None, work_item_iid: int | None = None, group_id: str | None = None) -> tuple[str, dict]:
        """The merge request or work item meant, and its project's path."""
        kind = "merge_requests" if merge_request_iid else "work_items"
        if url:
            found = re.fullmatch(r"(groups/)?(.+?)/-/(merge_requests|work_items|issues|epics)/(\d{1,18})(/.*)?", self.address(url))
            if not found or found[5] and found[3] != "merge_requests":
                raise ToolError("Validation error: Invalid URL format. Expected: .../-/merge_requests/<iid>, .../-/work_items/<iid> or .../-/issues/<iid>")
            kind, iid = "merge_requests" if found[3] == "merge_requests" else "work_items", int(found[4])
            if iid != (merge_request_iid or work_item_iid or iid) or project_id and self.space("project", project_id).casefold() != found[2].casefold():
                raise ToolError("Validation error: url names another item than the other arguments do. Provide url alone")
            group_id, project_id = (found[2], None) if found[1] or found[3] == "epics" else (None, found[2])
        elif merge_request_iid and work_item_iid or not (merge_request_iid or work_item_iid) or not (project_id or group_id and work_item_iid):
            raise ToolError("Validation error: Provide url, or project_id with merge_request_iid or work_item_iid")
        else:
            iid = merge_request_iid or work_item_iid
        if group_id and not project_id:
            raise ToolError("Tool execution failed: work items of a group, such as epics, are not available here, only those of a project")
        path = self.space("project", project_id)
        item = next((item for item in self.projects[path].get(kind, []) if item["iid"] == iid), None)
        if not item or not self.may_see(path, item):
            raise ToolError("Merge request not found or inaccessible" if kind == "merge_requests" else f"Tool execution failed: Work item #{iid} not found or inaccessible")
        return path, item

    def person(self, username: str, *fields: str) -> dict:
        user = self.users[username]
        whole = {"id": gid("User", user["id"]), "name": user["name"], "username": username, "webUrl": SITE + username}
        return {field: whole[field] for field in fields or ("id", "username", "name")}

    def rest_user(self, username: str | None) -> dict | None:
        return username and {"id": self.users[username]["id"], "username": username, "name": self.users[username]["name"], "state": self.users[username].get("state", "active"), "web_url": SITE + username}

    def fresh(self) -> int:
        return self.top + self.new_number()

    def labels(self, path: str) -> dict[str, dict]:
        return self.projects[path].get("labels", {})

    def milestones(self, path: str) -> dict[int, dict]:
        return {milestone["id"]: milestone for milestone in self.projects[path].get("milestones", [])}

    @staticmethod
    def scoped(titles: list[str]) -> list[str]:
        """These labels, of those with one scope (priority::1, priority::2) only the last."""
        last = {title.rpartition("::")[0] or f"\0{title}": title for title in titles}
        return [title for title in dict.fromkeys(titles) if title in last.values()]

    # The repository

    def reached(self, path: str, sha: str) -> set[str]:
        """The commit and all before it."""
        commits, found, ahead = self.by_sha(path), set(), [sha]
        while ahead:
            if (sha := ahead.pop()) not in found:
                found.add(sha)
                ahead += commits[sha]["parents"]
        return found

    def by_sha(self, path: str) -> dict[str, dict]:
        return {commit["sha"]: commit for commit in self.projects[path]["commits"]}

    def newest(self, path: str, shas: set[str]) -> list[dict]:
        """These commits, newest first and none before its children."""
        return sorted((commit for commit in reversed(self.projects[path]["commits"]) if commit["sha"] in shas), key=lambda commit: commit["at"], reverse=True)

    def base(self, path: str, one_sha: str, other: str) -> str | None:
        shared = self.reached(path, one_sha) & self.reached(path, other)
        return next((commit["sha"] for commit in reversed(self.projects[path]["commits"]) if commit["sha"] in shared), None)

    def ends(self, path: str, mr: dict) -> tuple[str | None, str]:
        """Where a merge request's branches part, and its head."""
        if mr["state"] != "opened":
            return mr["base_sha"], mr["head_sha"]
        branches = self.projects[path]["branches"]
        return self.base(path, branches[mr["source_branch"]], branches[mr["target_branch"]]), branches[mr["source_branch"]]

    def commits_of(self, path: str, mr: dict) -> list[dict]:
        base, head = self.ends(path, mr)
        without = self.reached(path, self.projects[path]["branches"][mr["target_branch"]]) if mr["state"] == "opened" else self.reached(path, base)
        return self.newest(path, self.reached(path, head) - without)

    def tree(self, path: str, sha: str | None) -> dict:
        return self.trees[path, sha] if sha else {}

    def resolved(self, path: str, ref: str | None) -> str:
        """The commit a branch, a tag, HEAD, or a SHA of 7 characters or more names."""
        project = self.projects[path]
        ref = project["default_branch"] if ref in (None, "HEAD") else ref
        if ref in project["branches"] or ref in project.get("tags", {}):
            return project["branches"].get(ref) or project["tags"][ref]
        found = [sha for sha in self.by_sha(path) if re.fullmatch("[0-9a-f]{7,40}", ref) and sha.startswith(ref)]
        if len(found) != 1:
            raise ToolError(f"Ref '{ref[:200]}' not found. Provide an existing branch name, tag name, or commit SHA, or use HEAD for the default branch.")
        return found[0]

    def protection(self, path: str, branch: str) -> dict | None:
        project = self.projects[path]
        return project.get("protected", {project["default_branch"]: {"push": "maintainer", "merge": "maintainer"}}).get(branch)

    def can_push(self, path: str, branch: str, merging: bool = False) -> bool:
        rule, role = self.protection(path, branch), self.role(path)
        return role >= min([(ROLES | {"none": 99})[rule[key]] for key in ("push", *(["merge"] if merging else []))]) if rule else role >= DEVELOPER

    def commit(self, path: str, parents: list[str], tree: dict, message: str) -> str:
        """A new commit with these files."""
        before = self.tree(path, parents[0]) if parents else {}
        files = {name: tree.get(name) for name in sorted({**before, **tree}) if before.get(name) != tree.get(name)}
        sha = hashlib.sha1(dumped([path, str(self.today), self.new_number(), len(self.projects[path]["commits"]), parents, message, files]).encode()).hexdigest()
        self.projects[path]["commits"].append({"sha": sha, "parents": parents, "author": self.me, "at": self.now, "message": message, "files": files})
        self.trees[path, sha] = tree
        return sha

    def move(self, path: str, branch: str, sha: str, merging: dict | None = None) -> None:
        """The branch at a new commit, ``merging`` the merge request that brings it there, and all that follows."""
        project, others = self.projects[path], []
        for mr in project.get("merge_requests", []):
            if mr["state"] == "opened" and mr["target_branch"] == branch and mr is not merging:
                base, head = self.ends(path, mr)
                if self.commits_of(path, mr) and head in self.reached(path, sha):
                    others.append((mr, base, head))
            elif mr["state"] == "opened" and mr["source_branch"] == branch:
                mr["updated_at"] = self.now
                mr.pop("approved_by", None)
        old = self.reached(path, project["branches"][branch]) if branch in project["branches"] else set()
        project["branches"][branch] = sha
        # A merge request all of whose commits came to its target another way is merged, too.
        for mr, base, head in others:
            self.finish(mr, base, head)
        if branch == project["default_branch"]:
            texts = [commit["message"] for commit in self.newest(path, self.reached(path, sha) - old)] + [text for mr in [*([merging] if merging else []), *(mr for mr, *_ in others)] for text in self.said(path, mr)]
            for where, item in [found for text in texts for found in self.named(path, text, closing=True)]:
                if item["state"] == "opened" and self.edits_item(where, item):
                    item.update(state="closed", closed_at=self.now, updated_at=self.now)

    def said(self, path: str, mr: dict) -> list[str]:
        """The texts of a merge request that may name what it closes."""
        return [mr["title"], mr.get("description", ""), *(commit["message"] for commit in self.commits_of(path, mr))]

    def finish(self, mr: dict, base: str | None, head: str) -> None:
        mr.update(state="merged", head_sha=head, base_sha=base or head, merged_at=self.now, merged_by=self.me, updated_at=self.now)

    def named(self, path: str, text: str, closing: bool = False) -> list[tuple[str, dict]]:
        """The work items a text names, or those it is to close, that the account sees."""
        found = []
        for part in CLOSES.findall(text) if closing else [text]:
            for other, iid, linked, number in MENTION.findall(part):
                wanted = (other or linked or path).casefold()
                for where in (where for where in self.projects if where.casefold() == wanted):
                    found += [(where, item) for item in self.projects[where].get("work_items", []) if item["iid"] == int(iid or number) and self.may_see(where, item)]
        return found

    def status(self, path: str, mr: dict) -> str:
        """Whether it can be merged, or the first reason why not."""
        project = self.projects[path]
        if mr["state"] != "opened":
            return "NOT_OPEN"
        if DRAFT.match(mr["title"]):
            return "DRAFT_STATUS"
        if project.get("threads_must_be_resolved") and any(self.resolvable(one) and "resolved_by" not in one for one in mr.get("discussions", [])):
            return "DISCUSSIONS_NOT_RESOLVED"
        if len(mr.get("approved_by", [])) < project.get("approvals_required", 0):
            return "NOT_APPROVED"
        if not self.commits_of(path, mr):
            return "COMMITS_STATUS"
        if self.conflicts(path, mr):
            return "CONFLICT"
        pipelines = [one_ for one_ in project.get("pipelines", []) if one_["sha"] == self.ends(path, mr)[1]]
        pipeline = max(pipelines, key=by_id)["status"] if pipelines else None
        if project.get("pipeline_must_succeed") and pipeline != "success":
            return "CI_MUST_PASS" if pipeline in {None, *ENDED} else "CI_STILL_RUNNING"
        return "MERGEABLE"

    def conflicts(self, path: str, mr: dict) -> bool:
        return mr["state"] == "opened" and self.merge_tree(path, mr) is None

    def merge_tree(self, path: str, mr: dict) -> dict | None:
        base, head = self.ends(path, mr)
        return combined(self.tree(path, base), self.tree(path, self.projects[path]["branches"][mr["target_branch"]]), self.tree(path, head))

    def merge(self, path: str, mr: dict, squash: bool = False, remove_source_branch: bool = False, commit_message: str | None = None, squash_commit_message: str | None = None) -> None:
        project, (base, head), tree = self.projects[path], self.ends(path, mr), self.merge_tree(path, mr)
        source, target, commits, side = mr["source_branch"], mr["target_branch"], self.commits_of(path, mr), head
        if squash and (len(commits) > 1 or squash_commit_message):
            side, mr["squash"] = self.commit(path, [base] if base else [], self.tree(path, head), squash_commit_message or mr["title"]), True
        closes = list(dict.fromkeys(f"{'' if where == path else where}#{item['iid']}" for text in self.said(path, mr) for where, item in self.named(path, text, closing=True))) if target == project["default_branch"] else []
        parts = [f"Merge branch '{source}' into '{target}'", mr["title"], f"Closes {' and '.join(filter(None, [', '.join(closes[:-1]), closes[-1]]))}" if closes else "", f"See merge request {path}!{mr['iid']}"]
        made = self.commit(path, [project["branches"][target], side], tree, commit_message or "\n\n".join(filter(None, parts)))
        self.finish(mr, base, head)
        mr["merge_commit_sha"] = made
        self.move(path, target, made, mr)
        if remove_source_branch and source in project["branches"] and source != project["default_branch"] and not self.protection(path, source) and self.can_push(path, source):
            for other in project["merge_requests"]:
                if other["state"] == "opened" and source in (other["source_branch"], other["target_branch"]):
                    if other["source_branch"] in (source, target) or any(one_["state"] == "opened" and (one_["source_branch"], one_["target_branch"]) == (other["source_branch"], target) for one_ in project["merge_requests"]):
                        base, head = self.ends(path, other)
                        self.shut(other, base or head, head)
                    else:
                        other.update(target_branch=target, updated_at=self.now)
            del project["branches"][source]

    def shut(self, mr: dict, base: str, head: str) -> None:
        mr.update(state="closed", closed_at=self.now, updated_at=self.now, head_sha=head, base_sha=base)

    # Search

    @staticmethod
    def matching(items: list, search: str | None, texts: Callable) -> list:
        """The items that have as many of the words as any has, in their order; #12 or !12 is one's number."""
        if not search:
            return items
        if len(search) > 1000:
            raise ToolError("Search query is too long: 1,000 characters at most")
        if number := re.fullmatch(r"\s*[#!](\d{1,9})\s*", search):
            return [item for item in items if isinstance(item, dict) and item.get("iid") == int(number[1]) or isinstance(item, tuple) and item[1].get("iid") == int(number[1])]
        words = terms(search)
        if not words:
            return [item for item in items if any(search.strip() in text for text in texts(item)) and search.strip()]
        query = " ".join(dict.fromkeys([word for word in words if word.lower() not in SMALL] or words))
        for start in (False, True):
            counts = [hits(query, *texts(item), start=start) for item in items]
            if best := max(counts, default=0):
                return [item for item, count in zip(items, counts) if count == best]
        return []

    def search(self, scope: str, search: str, group_id: str | None = None, project_id: str | None = None, state: str | None = None, confidential: bool | None = None, order_by: str | None = None, sort: str | None = None, page: int = 1, per_page: int = 20) -> str:
        if group_id and project_id:
            raise ToolError("Validation error: Provide group_id or project_id, not both")
        kind, path = ("project", self.space("project", project_id)) if project_id else ("group", self.space("group", group_id) if group_id else "")
        level, only = ("project" if project_id else "group" if group_id else "instance-wide"), ("blobs", "commits")
        if project_id and scope == "projects" or not project_id and scope in only:
            raise ToolError(f"scope '{scope}' is not available for {level} search." + (" To use this scope, provide project_id." if scope in only else " Leave out project_id to use it."))
        states = {"work_items": ("opened", "closed", "all"), "merge_requests": ("opened", "closed", "merged", "locked", "all")}.get(scope, (state,))
        if state and state not in states or (order_by or "created_at") != "created_at" or (sort or "desc") not in ("asc", "desc"):
            raise ToolError(f"Validation error: state must be one of {', '.join(filter(None, states))}; order_by created_at; sort asc or desc")
        inside, up = self.within(kind, path), sort == "asc"
        if scope == "blobs":
            found = self.blobs(path, search)
        elif scope == "commits":
            self.project(project_id=project_id)
            commits = self.newest(path, self.reached(path, self.resolved(path, None))) if self.projects[path]["commits"] else []
            found = [commit for commit in commits if re.fullmatch("[0-9a-f]{7,40}", search.strip()) and commit["sha"].startswith(search.strip())] or self.matching(commits, search, lambda commit: (commit["message"],))
            found = [self.rest_commit(path, commit) for commit in (reversed(found) if up else found)]
        elif scope == "projects":
            found = self.matching(inside, search, lambda at: (at, self.projects[at]["name"], self.projects[at].get("description", "")))
            found = [self.rest_space(at) | {"path_with_namespace": at, "default_branch": self.projects[at]["default_branch"], "archived": self.projects[at].get("archived", False)} for at in found if not self.projects[at].get("archived")]
        elif scope == "milestones":
            found = [(at, one_) for at in inside for one_ in self.milestones(at).values() if project_id or not self.projects[at].get("archived")]
            found = sorted(self.matching(found, search, lambda pair: (pair[1]["title"], pair[1].get("description", ""))), key=lambda pair: pair[1]["id"], reverse=not up)
            found = [self.rest_milestone(at, one_["id"]) | {"project_id": self.projects[at]["id"], "description": one_.get("description"), "web_url": SITE[:-1] + self.milestone_path(at, one_)} for at, one_ in found]
        elif scope == "users":
            names = [name for name in self.users if not path or any(self.role(at, name) for at in inside)]
            found = [self.rest_user(name) for name in self.matching(names, search, lambda name: (name, self.users[name]["name"], self.users[name].get("email", "")))]
        else:
            items = [pair for pair in self.every(inside, scope) if state in (None, "all", pair[1]["state"]) and (scope != "work_items" or confidential in (None, pair[1].get("confidential", False))) and not (self.projects[pair[0]].get("archived") and not project_id)]
            found = sorted(self.matching(items, search, self.words_of), key=lambda pair: (pair[1]["created_at"], pair[1]["id"]), reverse=not up)
            found = [(self.rest_work if scope == "work_items" else self.rest_merge)(*pair) for pair in numbered(found, page, per_page)]
            return dumped(found)
        return dumped(numbered(found, page, per_page))

    @staticmethod
    def words_of(pair: tuple[str, dict]) -> tuple[str, str]:
        return pair[1]["title"], pair[1].get("description", "")

    def every(self, paths: list[str], kind: str) -> list[tuple[str, dict]]:
        return [(path, item) for path in paths for item in self.projects[path].get(kind, []) if self.may_see(path, item)]

    def blobs(self, path: str, search: str) -> list[dict]:
        """Files of the default branch by a text in them or in their path, any case, the first place in each."""
        self.project(project_id=path)
        filters = re.findall(r"(?:^|(?<=\s))(-?)(filename|path|extension):(\S+)", search)
        text = " ".join(re.sub(r"(?:^|(?<=\s))-?(?:filename|path|extension):\S+", " ", search).split()).casefold()
        if not text and not filters:
            raise ToolError("Validation error: search is empty")

        def fits(name: str, kind: str, value: str) -> bool:
            name, value = name.lower(), value.lower()
            last = name.rpartition("/")[2]
            return last.rpartition(".")[2] == value.lstrip(".") and "." in last if kind == "extension" else fnmatch.fnmatchcase(last, value) or value in last if kind == "filename" else fnmatch.fnmatchcase(name, f"*{value}*")

        found, ref = [], self.projects[path]["default_branch"]
        for name, content in sorted(self.tree(path, self.projects[path]["branches"].get(ref)).items()):
            if not all(fits(name, kind, value) != bool(negated) for negated, kind, value in filters):
                continue
            rows = lines(content) if isinstance(content, str) else []
            places = [at for at, line in enumerate(rows) if text in " ".join(line.split()).casefold()]
            row = places[0] if places else None
            if row is None and text not in name.casefold() and text:
                continue
            start = max((row or 0) - 3, 0)
            found.append({"basename": name.rpartition(".")[0] or name, "data": "".join(rows[start:start + 7]), "path": name, "filename": name, "id": None, "ref": ref, "startline": start + 1, "project_id": self.projects[path]["id"]} | ({"matching_lines": [at + 1 for at in places]} if text and len(places) > 1 else {}))
        return found

    # REST objects

    def rest_space(self, path: str) -> dict:
        space = self.projects[path]
        return {"id": space["id"], "name": space["name"], "path": path.rpartition("/")[2], "description": space.get("description"), "visibility": space.get("visibility", "private"), "web_url": SITE + path}

    def rest_milestone(self, path: str, id: int | None) -> dict | None:
        one_ = self.milestones(path).get(id)
        return one_ and {"id": id, "iid": one_["iid"], "title": one_["title"], "state": one_.get("state", "active"), "due_date": one_.get("due_date"), "start_date": one_.get("start_date")}

    def milestone_path(self, path: str, one_: dict) -> str:
        return f"/{path}/-/milestones/{one_['iid']}"

    def rest_item(self, path: str, item: dict, mark: str) -> dict:
        return {
            "id": item["id"], "iid": item["iid"], "project_id": self.projects[path]["id"], "title": item["title"], "description": item.get("description", ""), "state": item["state"], "created_at": item["created_at"], "updated_at": item["updated_at"],
            "closed_at": item.get("closed_at"), "labels": sorted(item.get("labels", [])), "milestone": self.rest_milestone(path, item.get("milestone")), "assignees": [self.rest_user(name) for name in item.get("assignees", [])], "author": self.rest_user(item["author"]),
            "references": {"short": f"{mark}{item['iid']}", "full": f"{path}{mark}{item['iid']}"}, "web_url": self.link(path, item), "discussion_locked": item.get("locked", False),
        }

    def rest_work(self, path: str, item: dict) -> dict:
        return self.rest_item(path, item, "#") | {"type": item["type"].upper(), "confidential": item.get("confidential", False), "due_date": item.get("due_date")}

    def rest_merge(self, path: str, mr: dict) -> dict:
        status = self.status(path, mr)
        return self.rest_item(path, mr, "!") | {
            "merged_by": self.rest_user(mr.get("merged_by")), "merged_at": mr.get("merged_at"), "target_branch": mr["target_branch"], "source_branch": mr["source_branch"], "reviewers": [self.rest_user(name) for name in mr.get("reviewers", [])],
            "draft": bool(DRAFT.match(mr["title"])), "detailed_merge_status": status.lower(), "sha": self.ends(path, mr)[1], "merge_commit_sha": mr.get("merge_commit_sha"),
            "force_remove_source_branch": mr.get("remove_source_branch", False), "squash": mr.get("squash", False), "has_conflicts": self.conflicts(path, mr),
        }

    def signed(self, commit: dict) -> tuple[str, str]:
        author = commit["author"]
        if isinstance(author, dict):
            return author["name"], author["email"]
        return self.users[author]["name"], self.users[author].get("email") or f"{self.users[author]['id']}-{author}@users.noreply.gitlab.com"

    def rest_commit(self, path: str, commit: dict) -> dict:
        name, email = self.signed(commit)
        return {"id": commit["sha"], "short_id": commit["sha"][:8], "created_at": commit["at"], "parent_ids": commit["parents"], "title": commit["message"].strip().split("\n")[0], "message": commit["message"], "author_name": name, "author_email": email, "authored_date": commit["at"], "committed_date": commit["at"], "web_url": f"{SITE}{path}/-/commit/{commit['sha']}"}

    def link(self, path: str, item: dict) -> str:
        return f"{SITE}{path}/-/{'merge_requests' if 'source_branch' in item else 'issues' if item['type'] in ('Issue', 'Ticket') else 'issues/incident' if item['type'] == 'Incident' else 'work_items'}/{item['iid']}"

    # People, projects, labels and milestones

    def get_user(self, username: str | None = None, id: int | None = None, me: bool = False) -> str:
        if (username is not None) + (id is not None) + me != 1:
            raise ToolError("Validation error: Provide exactly one of username, id, or me")
        name = self.me if me else next((name for name, user in self.users.items() if user["id"] == id or username and name.casefold() == username.removeprefix("@").casefold()), None)
        if not name:
            raise ToolError("User not found or inaccessible. search with scope users finds people by name")
        return dumped(self.rest_user(name))

    def get_project(self, url: str | None = None, project_id: str | None = None, include: list | None = None) -> str:
        path = self.project(url, project_id)
        project = self.projects[path]
        found = {"id": project["id"], "path_with_namespace": path, "default_branch": project["default_branch"] if project["branches"] else None, "visibility": project.get("visibility", "private"), "web_url": SITE + path}
        if include:
            found["work_item_types"] = [{"id": gid("WorkItems::Type", id), "name": name, "icon_name": f"work-item-{name.lower()}", "widget_types": [widget for widget in WIDGETS if name != "Incident" or widget != "START_AND_DUE_DATE"]} for name, id in KINDS.items()]
        return dumped(found)

    def list_projects(self, group_id: str | None = None, min_access_level: str | None = None, search: str | None = None, visibility: str | None = None, archived: str = "exclude", first: int | None = None, after: str | None = None) -> str:
        group, deep = self.space("group", group_id) if group_id else "", not min_access_level and not visibility
        least = ROLES[min_access_level] if min_access_level else 0 if group else 1
        found = [
            path for path in self.within("group", group) if self.role(path) >= least and visibility in (None, self.projects[path].get("visibility", "private")) and (not group or deep or path.rpartition("/")[0] == group)
            and (archived == "include" or self.projects[path].get("archived", False) == (archived == "only"))
        ]
        found = sorted(self.matching(found, search, lambda path: (path, self.projects[path]["name"], self.projects[path].get("description", ""))), key=lambda path: -self.projects[path]["id"])
        page = paged(found, str, first, after)
        page["nodes"] = [{"id": self.projects[path]["id"], "fullPath": path, "name": self.projects[path]["name"], "webUrl": SITE + path, "visibility": self.projects[path].get("visibility", "private"), "archived": self.projects[path].get("archived", False)} for path in page["nodes"]]
        return dumped(page | ({"subgroupsIncluded": deep} if group else {}))

    def list_project_members(self, project_id: str, access_levels: list | None = None, include_inherited: bool = False, query: str | None = None, first: int | None = None, after: str | None = None) -> str:
        path = self.space("project", project_id)
        levels = {name: self.role(path, name) for name in self.users if self.role(path, name)}
        roles = {level: role for role, level in ROLES.items()}
        found = self.matching(sorted((name for name in levels if not access_levels or roles[levels[name]] in access_levels), key=lambda name: self.users[name]["id"]), query, lambda name: (name, self.users[name]["name"]))
        page = paged(found, str, first, after)
        rows = [{"id": self.users[name]["id"], "username": name, "name": self.users[name]["name"], "state": self.users[name].get("state", "active"), "access_level": levels[name], "access_level_name": roles[levels[name]].replace("_", " ").title(), "expires_at": None} for name in page["nodes"]]
        return dumped({"items": rows, "metadata": {"has_next_page": page["pageInfo"]["hasNextPage"], "end_cursor": page["pageInfo"]["endCursor"]}})

    def search_labels(self, project_id: str | None = None, group_id: str | None = None, full_path: str | None = None, is_project: bool | None = None, search: str | list | None = None) -> str:
        if sum(map(bool, (project_id, group_id, full_path))) != 1 or full_path and is_project is None:
            raise ToolError("Validation error: Provide exactly one of project_id, group_id, or full_path; full_path requires is_project")
        kind = "project" if project_id or full_path and is_project else "group"
        path = self.space(kind, project_id or group_id or full_path)
        labels = {f"{title}\0{other}": label for other in self.within(kind, path) for title, label in self.labels(other).items()}
        found = {}
        for term in dict.fromkeys(search if isinstance(search, list) else [search]):
            titles = {key: key.partition("\0")[0] for key in sorted(labels)}
            near = [key for key, title in titles.items() if term and term.casefold() in title.casefold()]
            found |= {labels[key]["id"]: titles[key] for key in near or self.matching(list(titles), term, lambda key: (titles[key], labels[key].get("description", "")))}
        return dumped([{"id": gid("ProjectLabel", id), "title": title} for id, title in found.items()])

    def list_milestones(self, url: str | None = None, project_id: str | None = None, group_id: str | None = None, state: str | None = None, search: str | None = None, include_ancestors: bool = False, include_descendants: bool = False, first: int | None = None, after: str | None = None) -> str:
        kind, path = self.parent(url, project_id, group_id)
        if kind == "group" and not include_descendants:
            raise ToolError("Milestones here are those of projects: set include_descendants to list those of the projects of a group")
        found = [(at, one_) for at in self.within(kind, path) for one_ in self.milestones(at).values() if state in (None, one_.get("state", "active"))]
        found = sorted(self.matching(found, search, lambda pair: (pair[1]["title"],)), key=lambda pair: (pair[1].get("due_date", "9999"), pair[1]["id"]))
        page = paged(found, lambda pair: pair[1]["id"], first, after)
        page["nodes"] = [{"id": gid("Milestone", one_["id"]), "iid": str(one_["iid"]), "title": one_["title"], "description": one_.get("description"), "state": one_.get("state", "active"), "dueDate": one_.get("due_date"), "startDate": one_.get("start_date"), "webPath": self.milestone_path(at, one_)} for at, one_ in page["nodes"]]
        return dumped(page)

    # Work items

    @staticmethod
    def resolvable(discussion: dict) -> bool:
        notes = discussion["notes"]
        return not notes[0].get("system") and bool({"thread", "position"} & set(discussion) or len(notes) > 1)

    def notes(self, path: str, item: dict) -> list[tuple[dict, dict]]:
        """The notes the account sees, oldest first, each after its discussion."""
        found = [(discussion, note) for discussion in item.get("discussions", []) for note in discussion["notes"] if not note.get("internal") or self.role(path)]
        return sorted(found, key=lambda pair: (pair[1]["created_at"], pair[1]["id"]))

    def note_facets(self, path: str, item: dict, facets: list, given: dict) -> dict:
        """The notes and discussions asked for, in the form of the query for a merge request or a work item."""
        if "notes" in facets and "discussions" in facets:
            raise ToolError("notes and discussions cannot be combined in include. Request one of them, then the other in a second call.")
        notes, work, found = self.notes(path, item), "source_branch" not in item, {}

        def shown(discussion: dict, note: dict, url: bool) -> dict:
            row = {"id": gid("Note", note["id"])} | ({"webUrl": f"{self.link(path, item)}#note_{note['id']}"} if url else {}) | {"body": note["body"], "system": note.get("system", False), "internal": note.get("internal", False), "createdAt": note["created_at"]}
            return row | {"updatedAt": note.get("updated_at", note["created_at"]), "author": self.person(note["author"], *(("id", "name", "username", "webUrl") if work else ()))}

        def state(discussion: dict) -> dict:
            return {"id": gid("Discussion", discussion["id"]), "resolvable": self.resolvable(discussion), "resolved": "resolved_by" in discussion}

        if "notes" in facets:
            limits = {key: given.get(f"notes_{key}") for key in ("first", "after", "last", "before")}
            if (limits["first"] or limits["after"]) and (limits["last"] or limits["before"]):
                raise ToolError("Provide notes_first and notes_after, or notes_last and notes_before, not both")
            page = paged(notes, lambda pair: pair[1]["id"], **limits, size=100, whole=True)
            rows = []
            for discussion, note in page["nodes"]:
                by = {} if work else {"resolvedBy": self.person(discussion["resolved_by"]) if "resolved_by" in discussion else None}
                rows.append(shown(discussion, note, not work) | ({} if work else {"position": placed(discussion.get("position"))}) | {"discussion": {"id": gid("Discussion", discussion["id"])} if work else state(discussion) | by})
            if not work:
                threads = [one_ for one_ in item.get("discussions", []) if self.resolvable(one_)]
                found |= {"resolvedDiscussionsCount": sum("resolved_by" in one_ for one_ in threads), "resolvableDiscussionsCount": len(threads)}
            found["notes"] = {"pageInfo": page["pageInfo"], "count": len(notes), "nodes": rows}
        if "discussions" in facets:
            wanted = {"only_comments": (False,), "only_activity": (True,)}.get(given.get("discussions_filter"), (False, True))
            threads = {}
            for discussion, note in notes:
                if note.get("system", False) in wanted:
                    threads.setdefault(discussion["id"], (discussion, []))[1].append(note)
            page = paged(list(threads.values()), lambda pair: pair[0]["id"], given.get("discussions_first") or (None if work else 50), given.get("discussions_after"))
            found["discussions"] = page | {"nodes": [state(discussion) | {"notes": {"nodes": [shown(discussion, note, False) for note in rows]}} for discussion, rows in page["nodes"]]}
        return found

    def get_work_item(self, **given) -> str:
        path, item = self.target(given.get("url"), given.get("project_id"), None, given.get("work_item_iid"))
        if "source_branch" in item:
            raise ToolError("Validation error: the URL is of a merge request; use get_merge_request")
        labels, milestone, facets = self.labels(path), self.milestones(path).get(item.get("milestone")), given.get("include", [])
        people = ("id", "name", "username", "webUrl")
        above = self.items.get(item.get("parent"))
        above = above if above and self.may_see(*above) else None
        related = {}
        if "related_merge_requests" in facets:
            found = [(where, mr) for where, mr in self.every(list(self.projects), "merge_requests") if self.names(where, mr, item)]
            page = paged(sorted(found, key=lambda pair: pair[1]["id"]), lambda pair: pair[1]["id"], given.get("related_merge_requests_first"), given.get("related_merge_requests_after"))
            page["nodes"] = [
                {"id": gid("MergeRequest", mr["id"]), "iid": str(mr["iid"]), "title": mr["title"], "state": mr["state"], "draft": bool(DRAFT.match(mr["title"])), "webUrl": self.link(where, mr), "createdAt": mr["created_at"], "mergedAt": mr.get("merged_at"), "author": self.person(mr["author"])}
                for where, mr in page["nodes"]
            ]
            related = {"relatedMergeRequests": page}
        return dumped(self.compact(path, item) | {
            "description": item.get("description", ""), "confidential": item.get("confidential", False), "closedAt": item.get("closed_at"), "author": self.person(item["author"], *people), "namespace": {"id": gid("Namespaces::ProjectNamespace", self.projects[path]["id"]), "fullPath": path},
            "features": {
                "notes": self.note_facets(path, item, facets, given),
                "assignees": {"assignees": {"nodes": [self.person(name, *people) for name in item.get("assignees", [])]}},
                "labels": {"labels": {"nodes": [{"id": gid("Label", labels[title]["id"]), "title": title, "color": labels[title].get("color"), "description": labels[title].get("description")} for title in sorted(item.get("labels", []))]}},
                "milestone": {"milestone": milestone and {"id": gid("Milestone", milestone["id"]), "title": milestone["title"], "dueDate": milestone.get("due_date"), "startDate": milestone.get("start_date")}},
                "startAndDueDate": None if item["type"] == "Incident" else {"dueDate": item.get("due_date"), "startDate": item.get("start_date")},
                "hierarchy": {"hasChildren": any(other.get("parent") == item["id"] and self.may_see(where, other) for where, other in self.items.values()), "hasParent": above is not None, "parent": above and {"id": gid("WorkItem", above[1]["id"]), "iid": str(above[1]["iid"]), "title": above[1]["title"], "webUrl": self.link(*above)}},
                "development": related,
            },
        })

    def names(self, path: str, mr: dict, item: dict) -> bool:
        texts = [mr["title"], mr.get("description", ""), *(note["body"] for _, note in self.notes(path, mr)), *(commit["message"] for commit in self.commits_of(path, mr))]
        return any(found is item for text in texts for _, found in self.named(path, text))

    def compact(self, path: str, item: dict) -> dict:
        return {
            "id": gid("WorkItem", item["id"]), "iid": str(item["iid"]), "title": item["title"], "state": "OPEN" if item["state"] == "opened" else "CLOSED", "webUrl": self.link(path, item), "reference": f"{path}#{item['iid']}",
            "createdAt": item["created_at"], "updatedAt": item["updated_at"], "workItemType": {"id": gid("WorkItems::Type", KINDS[item["type"]]), "name": item["type"]},
        }

    def list_work_items(self, url: str | None = None, group_id: str | None = None, project_id: str | None = None, search: str | None = None, sort: str = "CREATED_DESC", first: int | None = None, after: str | None = None, **given) -> str:
        kind, path = self.parent(url, project_id, group_id)
        key, _, way = sort.rpartition("_")
        key = {"CREATED": "created_at", "UPDATED": "updated_at", "CLOSED_AT": "closed_at", "TITLE": "title"}[key]
        titles, wildcard, today, above = given.get("milestone_title"), given.get("milestone_wildcard_id"), str(self.today), None
        if titles and wildcard:
            raise ToolError("Validation error: Provide milestone_title or milestone_wildcard_id, not both")
        if given.get("parent_iid"):
            above = self.target(None, path if kind == "project" else None, None, given["parent_iid"], path if kind == "group" else None)[1]["id"]
        limits = [(field, sign, moment(f"{field}_{sign}", given.get(f"{field}_{sign}"))) for field in ("created", "updated", "due") for sign in ("after", "before")]

        def fits(where: str, item: dict) -> bool:
            milestone = self.milestones(where).get(item.get("milestone"), {})
            started = milestone.get("state", "active") == "active" and ("start_date" in milestone or "due_date" in milestone) and milestone.get("start_date", today) <= today <= milestone.get("due_date", today)
            for field, sign, limit in limits:
                time = item.get("due_date" if field == "due" else f"{field}_at")
                if limit and (not time or (at(time).replace(tzinfo=UTC) - limit).total_seconds() * (1 if sign == "after" else -1) < (1e-6 if field == "due" else 0)):
                    return False
            return (
                given.get("state", "all") in ("all", item["state"]) and self.same(given.get("author_username"), [item["author"]]) and all(self.same(name, item.get("assignees", [])) for name in given.get("assignee_usernames", []))
                and all(self.same(title, item.get("labels", [])) for title in given.get("label_name", [])) and (not titles or milestone.get("title") in titles)
                and {None: True, "ANY": bool(milestone), "NONE": not milestone, "STARTED": started, "UPCOMING": milestone.get("state", "active") == "active" and milestone.get("due_date", "") > today}[wildcard]
                and (not given.get("types") or item["type"].upper() in given["types"]) and above in (None, item.get("parent"))
            )

        inside = [at_ for at_ in self.within(kind, path) if kind == "project" or not self.projects[at_].get("archived")]
        found = self.matching([pair for pair in self.every(inside, "work_items") if fits(*pair)], search, self.words_of)
        found = sorted(found, key=lambda pair: (pair[1].get(key, "").casefold(), pair[1]["id"]), reverse=way == "DESC")
        found = sorted(found, key=lambda pair: key not in pair[1])
        page = paged(found, lambda pair: pair[1]["id"], first, after)
        return dumped({"work_items": [self.compact(*pair) for pair in page["nodes"]], "pageInfo": page["pageInfo"]})

    @staticmethod
    def same(wanted: str | None, names: list[str]) -> bool:
        return not wanted or wanted.removeprefix("@").casefold() in map(str.casefold, names) or wanted.casefold() in map(str.casefold, names)

    def edits_item(self, path: str, item: dict) -> bool:
        """Whether the account may change a work item's title and description, and close or reopen it."""
        return not self.projects[path].get("archived") and self.may_see(path, item) and (self.role(path) > 0 or self.me in (item["author"], *item.get("assignees", [])))

    def people(self, path: str, item: dict, names: list | None, ids: list | None, what: str) -> list[str]:
        """The usernames of those to assign or to ask, each once."""
        if names is not None and ids is not None:
            raise ToolError(f"Validation error: Provide {what} by username or by id, not both.")
        known = {str(user["id"]): name for name, user in self.users.items()} if names is None else {name.casefold(): name for name in self.users}
        found = [known.get(str(name).removeprefix("@").casefold()) for name in (ids if names is None else names)]
        if None in found:
            raise ToolError("Validation error: One or more users could not be resolved. search with scope users finds them")
        for name in found:
            if not self.may_see(path, item | {"assignees": []}, name) and not (what == "assignees" and item.get("confidential") and self.role(path, name)) or self.users[name].get("state") == "blocked":
                raise ToolError(f"Tool execution failed: {name} cannot be one of the {what}: they have no access to this in {path}, or are blocked")
        return list(dict.fromkeys(found))

    def label_titles(self, path: str, names: list, ids: list = [], make: bool = False) -> list[str]:  # noqa: B006
        known = self.labels(path)
        by_number, by_name = {str(label["id"]): title for title, label in known.items()}, {title.casefold(): title for title in known}
        wanted = [by_number.get(bare(id)) for id in ids]
        if None in wanted:
            raise ToolError(f"Validation error: a label id is not one of {path}. search_labels lists them")
        names = [name.strip() for name in names if name.strip()]
        missing = [name for name in names if name.casefold() not in by_name]
        if missing and not make:
            raise ToolError(f"Validation error: Labels not found in {path}: {', '.join(missing)}")
        for name in dict.fromkeys(missing):
            if "," in name:
                raise ToolError(f"Validation error: a label's name has no comma: {name}")
        return list(dict.fromkeys(wanted + [by_name.get(name.casefold(), name) for name in names]))

    def milestone_id(self, path: str, id, title: str | None) -> int:
        known = self.milestones(path)
        found = next((one_ for one_ in known if str(one_) == bare(id)), None) if id else next((one_ for one_ in known if known[one_]["title"].casefold() == title.strip().casefold()), None)
        if found is None:
            raise ToolError(f"Validation error: Milestone '{id or title}' not found in {path}. list_milestones lists them")
        return found

    @staticmethod
    def keep(item: dict, changes: dict) -> None:
        """The changes made; what is None or empty is left out of the data."""
        for key, value in changes.items():
            item.pop(key, None)
            if value not in (None, "", []) and value is not False:
                item[key] = value

    def save_work_item(self, **given) -> str:
        update = "work_item_iid" in given or bool(re.search(r"/-/(?:work_items|issues|epics)/\d+(?:[/?#]|\Z)", given.get("url", "")))
        if ("url" in given) == ("project_id" in given):
            raise ToolError("Validation error: Provide exactly one of url or project_id")
        wrong = {"type_name", "label_ids", "labels"} if update else {"state", "add_label_ids", "add_labels", "remove_label_ids", "remove_labels", "clear_milestone", "description_edits"}
        if wrong := sorted(wrong & set(given)):
            raise ToolError(f"Validation error: {wrong[0]} can only be used when {'creating (omit work_item_iid)' if update else 'updating (provide work_item_iid)'}")
        if update:
            path, item = self.target(given.get("url"), given.get("project_id"), None, given.get("work_item_iid"))
            if not self.edits_item(path, item) or not self.role(path) and set(given) - {"url", "project_id", "work_item_iid", "title", "description", "description_edits", "state"}:
                raise ToolError("Tool execution failed: you don't have permission to change this work item: that takes a role in the project, or for its title, description and state to be its author or assignee")
        else:
            kind, path = self.parent(given.get("url"), given.get("project_id"))
            if kind == "group":
                raise ToolError("Tool execution failed: work items of a group, such as epics, are not available here, only those of a project")
            if "title" not in given or "type_name" not in given:
                raise ToolError(f"Validation error: {'type_name' if 'title' in given else 'title'} is required when creating a work item")
            names = [name for name in KINDS if name != "Ticket"]
            type_ = next((name for name in names if name.casefold() == given["type_name"].strip().casefold()), None)
            if not type_:
                raise ToolError(f"Validation error: Work item type '{given['type_name']}' not found. Valid types: {', '.join(names)}")
            self.allowed(path, 0, "create a work item")
            if not self.role(path) and (extra := sorted(set(given) - {"url", "project_id", "title", "type_name", "description", "confidential"})):
                raise ToolError(f"Tool execution failed: only members of {path} can set {', '.join(extra)}: leave that out")
            item = {"type": type_, "author": self.me, "state": "opened"}
        changes = {key: given[key] for key in ("confidential", "start_date", "due_date") if key in given}
        if "title" in given:
            changes["title"] = self.titled(given["title"])
        if "description" in given:
            if "description_edits" in given:
                raise ToolError("Validation error: Provide either description or description_edits, not both")
            no_actions(given["description"], "description")
            changes["description"] = given["description"]
        elif "description_edits" in given:
            text = item.get("description", "")
            for edit in given["description_edits"]:
                text = replaced(text, edit["old_str"], edit["new_str"], "description")
            if len(text) > 1048576 or set(QUICK.findall(text)) - set(QUICK.findall(item.get("description", ""))):
                raise ToolError("Validation error: the description is over 1048576 characters, or has a line that starts with a quick action (/...)")
            changes["description"] = text
        after = item | changes
        for key in ("start_date", "due_date"):
            if key in changes and (moment(key, changes[key]) is None or not re.fullmatch(r"\d{4}-\d\d-\d\d", changes[key], re.A) or after["type"] == "Incident"):
                raise ToolError(f"Validation error: {key} is YYYY-MM-DD, and an incident has none")
        if after.get("start_date", "") > after.get("due_date", "9999"):
            raise ToolError("Validation error: Due date must be greater than or equal to start date")
        if "assignee_ids" in given:
            changes["assignees"] = self.people(path, after, None, given["assignee_ids"], "assignees")
        if {"labels", "label_ids", "add_labels", "add_label_ids", "remove_labels", "remove_label_ids"} & set(given):
            new = self.label_titles(path, given.get("labels", []) + given.get("add_labels", []), given.get("label_ids", []) + given.get("add_label_ids", []))
            gone = self.label_titles(path, given.get("remove_labels", []), given.get("remove_label_ids", []))
            changes["labels"] = self.scoped([title for title in item.get("labels", []) if title not in new] + new)
            changes["labels"] = [title for title in changes["labels"] if title not in gone]
        if given.get("clear_milestone") and {"milestone", "milestone_id"} & set(given):
            raise ToolError("Validation error: clear_milestone cannot be used with milestone or milestone_id")
        if given.get("clear_milestone") or {"milestone", "milestone_id"} & set(given):
            changes["milestone"] = None if given.get("clear_milestone") else self.milestone_id(path, given.get("milestone_id"), given.get("milestone"))
        if "parent_id" in given:
            above = self.items.get(int(bare(given["parent_id"]))) if re.fullmatch(r"\d{1,18}", bare(given["parent_id"]), re.A) else None
            if not above or not self.may_see(*above) or item["type"] != "Task" or above[1]["type"] == "Task":
                raise ToolError(f"Tool execution failed: work item {given['parent_id']} cannot be the parent of this one: it is not found, or not an issue, incident or ticket above a task")
            changes["parent"] = above[1]["id"]
        if given.get("state") and given["state"] != item["state"]:
            if given["state"] == "opened" and item.get("locked"):
                raise ToolError("Tool execution failed: its discussion is locked, and must be unlocked before it is reopened")
            changes |= {"state": given["state"], "closed_at": self.now if given["state"] == "closed" else None}
        if update and not changes and "state" not in given:
            raise ToolError("Validation error: nothing to change: provide a field to set")
        if not update:
            items = self.projects[path].setdefault("work_items", [])
            item |= {"id": self.fresh(), "iid": max([one_["iid"] for one_ in items], default=0) + 1, "created_at": self.now}
            items.append(item)
        self.keep(item, changes)
        item["updated_at"] = self.now
        return dumped({"id": gid("WorkItem", item["id"]), "iid": str(item["iid"]), "type": item["type"], "title": item["title"], "state": "OPEN" if item["state"] == "opened" else "CLOSED", "confidential": item.get("confidential", False), "web_url": self.link(path, item)})

    @staticmethod
    def titled(title: str) -> str:
        title = title.strip()
        if not title or len(title) > 255:
            raise ToolError(f"Validation error: Title {'is too long (maximum is 255 characters)' if title else 'can’t be blank'}")
        return title

    # Comments

    def save_note(self, **given) -> str:
        method = given.get("method") or ("reply_discussion" if "discussion_id" in given else "create_note")
        path, item = self.commented(given, method, {"create_note": ("body internal? resolvable?"), "reply_discussion": "body discussion_id internal?", "resolve_discussion": "discussion_id resolved"})
        if method == "resolve_discussion":
            return self.resolve(path, item, given)
        if given.get("resolvable") and "source_branch" not in item:
            raise ToolError("Validation error: resolvable: true is only supported for merge requests")
        discussion, note = self.write(path, item, given["body"], given.get("internal", False), given.get("resolvable", False), given.get("discussion_id"))
        found = {"id": gid("Note", note["id"]), "body": note["body"], "internal": note.get("internal", False)} | ({"resolvable": True} if given.get("resolvable") else {})
        return dumped({"note": found | {"createdAt": self.now, "updatedAt": self.now, "url": f"{self.link(path, item)}#note_{note['id']}", "author": self.person(self.me), "discussion": {"id": gid("Discussion", discussion["id"])}}, "errors": []})

    def commented(self, given: dict, method: str, rules: dict[str, str]) -> tuple[str, dict]:
        """What a call that writes about something is about, its arguments being those of its method."""
        named = {word.rstrip("?"): word[-1] == "?" for word in rules[method].split()}
        if missing := [name for name, free in named.items() if not free and name not in given]:
            raise ToolError(f"Validation error: Missing required parameters for {method}: {', '.join(missing)}")
        if extra := sorted(set(given) - set(named) - {"method", "url", "project_id", "merge_request_iid", "work_item_iid"}):
            raise ToolError(f"Validation error: Parameters not valid for method '{method}': {', '.join(extra)}")
        no_actions(given.get("body"), "note body")
        if not given.get("body", "-").strip():
            raise ToolError("Validation error: Note can't be blank")
        path, item = self.target(given.get("url"), given.get("project_id"), given.get("merge_request_iid"), given.get("work_item_iid"))
        if self.projects[path].get("archived") or item.get("locked") and not self.role(path):
            raise ToolError(f"Tool execution failed: {path} is archived, or the discussion is locked: only the project's members can comment")
        return path, item

    def write(self, path: str, item: dict, body: str, internal: bool = False, thread: bool = False, reply: str | None = None) -> tuple[dict, dict]:
        if internal and not self.role(path):
            raise ToolError("Tool execution failed: an internal note takes a role in the project")
        if reply:
            discussion = self.discussion(path, item, reply)
            internal = discussion["notes"][0].get("internal", False)
        else:
            number = self.new_number()
            discussion = {"id": hashlib.sha1(f"{item['id']} {self.today} {number} {len(item.get('discussions', []))}".encode()).hexdigest(), "notes": []} | ({"thread": True} if thread else {})
            item.setdefault("discussions", []).append(discussion)
        note = {"id": self.fresh(), "author": self.me, "body": body, "created_at": self.now} | ({"internal": True} if internal else {})
        discussion["notes"].append(note)
        item["updated_at"] = self.now
        return discussion, note

    def discussion(self, path: str, item: dict, id: str) -> dict:
        found = next((discussion for discussion, note in self.notes(path, item) if discussion["id"] == bare(id) and not note.get("system")), None)
        if not found:
            raise ToolError(f"Discussion '{id[:200]}' not found on this item: include discussions in {'get_merge_request' if 'source_branch' in item else 'get_work_item'} lists them")
        return found

    def resolve(self, path: str, item: dict, given: dict) -> str:
        discussion = self.discussion(path, item, given["discussion_id"])
        if not self.resolvable(discussion) or self.role(path) < DEVELOPER and self.me not in (item["author"], discussion["notes"][0]["author"]):
            raise ToolError("Tool execution failed: this discussion is a comment and no thread, or you may not resolve it: that takes the Developer role, or to have started it or authored the item")
        discussion.pop("resolved_by", None) if not given["resolved"] else discussion.setdefault("resolved_by", self.me)
        item["updated_at"] = self.now
        return dumped({"method": "resolve_discussion", "discussion_id": gid("Discussion", discussion["id"]), "resolved": given["resolved"], "web_url": f"{self.link(path, item)}#note_{discussion['notes'][0]['id']}"})

    def save_merge_request_review(self, method: str, **given) -> str:
        path, mr = self.commented(given, method, {
            "create_note": "body internal? resolvable?", "reply_discussion": "body discussion_id", "create_diff_note": "body old_path? new_path? old_line? new_line?", "resolve_discussion": "discussion_id resolved",
            "update_note": "body note_id?", "approve": "sha?", "unapprove": "",
        })
        if "source_branch" not in mr:
            raise ToolError("Validation error: Invalid merge request URL")
        if method == "resolve_discussion":
            return self.resolve(path, mr, given)
        if method in ("approve", "unapprove"):
            return self.approve(path, mr, method, given.get("sha"))
        if method == "update_note":
            discussion, note = self.rewrite(path, mr, given)
        else:
            position = self.position(path, mr, given) if method == "create_diff_note" else None
            discussion, note = self.write(path, mr, given["body"], given.get("internal", False), given.get("resolvable", False), given.get("discussion_id"))
            if position:
                discussion["position"] = position
        return dumped({"method": method, "note_id": note["id"], "discussion_id": gid("Discussion", discussion["id"]), "web_url": f"{self.link(path, mr)}#note_{note['id']}"} | ({"resolvable": True} if given.get("resolvable") else {}))

    def rewrite(self, path: str, mr: dict, given: dict) -> tuple[dict, dict]:
        """A note with another text."""
        linked = re.search(r"#note_(\d{1,18})\s*\Z", given.get("url", ""), re.A)
        id = given.get("note_id") or linked and int(linked[1])
        if not id or linked and int(linked[1]) != id:
            raise ToolError("Validation error: " + ("note_id does not match the note ID in the URL" if id else "note_id is required for this method"))
        discussion, note = next(((discussion, note) for discussion, note in self.notes(path, mr) if note["id"] == id), (None, None))
        if not note:
            raise ToolError("Note not found on this merge request: include notes in get_merge_request lists them")
        if note.get("system") or note["author"] != self.me and self.role(path) < ROLES["maintainer"]:
            raise ToolError("Tool execution failed: you don't have permission to edit this note: it is its author's, or a Maintainer's, to edit, and a system note is nobody's")
        note.update(body=given["body"], updated_at=self.now)
        mr["updated_at"] = self.now
        return discussion, note

    def position(self, path: str, mr: dict, given: dict) -> dict:
        """The line of the diff that a comment is on: an added one by its new number, a deleted one by its old, any other by both."""
        names, old, new = {key: given[key].removeprefix("/") for key in ("old_path", "new_path") if key in given}, given.get("old_line"), given.get("new_line")
        if not names or not (old or new):
            raise ToolError(f"Validation error: Provide {'old_line and/or new_line' if names else 'old_path and/or new_path'} for create_diff_note")
        changed = self.changes(path, mr)
        change = next((change for change in changed if all(change[key.removesuffix("_path")] == name for key, name in names.items())), None)
        if not change or not all(isinstance(text, str | None) for text in change["texts"]):
            raise ToolError(f"Failed to find diff file: this merge request changes {', '.join(change['new'] for change in changed)[:1000] or 'no file'}, and lines are only in text files")
        a, b = (lines(text or "") for text in change["texts"])
        # Each line's number before and after, 0 where it is not.
        pairs, done = [], (0, 0)
        for start, end, first, last in [*edits(a, b), (len(a), len(a), len(b), len(b))]:
            pairs += [(done[0] + at + 1, done[1] + at + 1) for at in range(start - done[0])] + [(at + 1, 0) for at in range(start, end)] + [(0, at + 1) for at in range(first, last)]
            done = end, last
        if (old or 0, new or 0) not in pairs:
            meant = next((pair for pair in pairs if new and pair[1] == new or not new and pair[0] == old), None)
            hint = f". For that line give {' and '.join(f'{key} {number}' for key, number in zip(('old_line', 'new_line'), meant) if number)} alone" if meant else ""
            raise ToolError(f"Failed to find diff line for: {change['new']}, old_line: {old or ''}, new_line: {new or ''}{hint}")
        return {"old_path": change["old"], "new_path": change["new"]} | {key: number for key, number in (("old_line", old), ("new_line", new)) if number}

    def approve(self, path: str, mr: dict, method: str, sha: str | None) -> str:
        head, approvers = self.ends(path, mr)[1], mr.get("approved_by", [])
        if self.role(path) < DEVELOPER:
            raise ToolError(f"You are not allowed to {method} this merge request.")
        if (self.me in approvers) == (method == "approve"):
            status = "already_approved" if method == "approve" else "not_approved"
        else:
            if mr["state"] != "opened":
                raise ToolError(f"Cannot {method}: the merge request is already {mr['state']}.")
            if sha and sha != head and method == "approve":
                raise ToolError(f"Validation error: SHA does not match HEAD of source branch: {head}")
            if mr["author"] == self.me and method == "approve":
                raise ToolError("You cannot approve this merge request (for example, the project may not allow authors or committers to approve).")
            self.keep(mr, {"approved_by": [*approvers, self.me] if method == "approve" else [name for name in approvers if name != self.me]})
            mr["updated_at"], status = self.now, f"{method}d"
        return dumped({"method": method, "status": status, "merge_request_url": self.link(path, mr), "diff_head_sha": head})

    # Merge requests

    def changes(self, path: str, mr: dict) -> list[dict]:
        return compared(*(self.tree(path, sha) for sha in self.ends(path, mr)))

    def merge_fields(self, path: str, mr: dict) -> dict:
        labels = self.labels(path)
        return {
            "id": gid("MergeRequest", mr["id"]), "iid": str(mr["iid"]), "title": mr["title"], "state": mr["state"], "webUrl": self.link(path, mr), "sourceBranch": mr["source_branch"], "targetBranch": mr["target_branch"], "createdAt": mr["created_at"], "updatedAt": mr["updated_at"],
            "draft": bool(DRAFT.match(mr["title"])), "author": self.person(mr["author"]), "reviewers": {"nodes": [self.person(name, "id", "username") for name in mr.get("reviewers", [])]},
            "labels": {"nodes": [{"id": gid("Label", labels[title]["id"]), "title": title} for title in sorted(mr.get("labels", []))]},
        }

    def get_merge_request(self, **given) -> str:
        facets, detail = given.get("include", []), given.get("detail", "stats")
        if "diffs" in facets and detail == "full_patch" and len(set(facets)) > 1:
            raise ToolError('Validation error: detail=full_patch cannot be combined with other include facets. Request include: ["diffs"] on its own, then the other facets in a second call.')
        path, mr = self.target(given.get("url"), given.get("project_id"), given.get("merge_request_iid"))
        if "source_branch" not in mr:
            raise ToolError("Validation error: Invalid merge request URL")
        status, head, approvers, needed = self.status(path, mr), self.ends(path, mr)[1], mr.get("approved_by", []), self.projects[path].get("approvals_required", 0)
        found = self.merge_fields(path, mr) | {"description": mr.get("description", ""), "mergedAt": mr.get("merged_at"), "mergeAfter": None, "diffHeadSha": head, "detailedMergeStatus": status, "conflicts": self.conflicts(path, mr)}
        found |= self.note_facets(path, mr, facets, given)
        if "approvals" in facets:
            found |= {"approved": len(approvers) >= needed, "approvedBy": {"pageInfo": {"hasNextPage": False}, "nodes": [self.person(name) for name in approvers]}, "approvalsRequired": needed, "approvalsLeft": max(0, needed - len(approvers))}
        if "diffs" in facets:
            changed = self.changes(path, mr)
            found |= {"diffStatsSummary": totals(changed), "diffsOverflow": False} | ({"diffStats": stats(changed)} if detail != "none" else {})
            if detail == "full_patch":
                page = paged(changed, lambda change: change["new"], given.get("diffs_first"), given.get("diffs_after"))
                found["diffs"] = page | {"nodes": patches(page["nodes"])}
        if "commits" in facets:
            page = paged(self.commits_of(path, mr), lambda commit: commit["sha"], given.get("commits_first", 100), given.get("commits_after"))
            found["commits"] = page | {"nodes": [self.commit_fields(path, commit) for commit in page["nodes"]]}
        if "pipelines" in facets:
            shas = {commit["sha"] for commit in self.commits_of(path, mr)}
            page = paged(sorted((one_ for one_ in self.projects[path].get("pipelines", []) if one_["sha"] in shas), key=lambda one_: -one_["id"]), by_id, given.get("pipelines_first", 100), given.get("pipelines_after"))
            found["pipelines"] = page | {"nodes": [
                {"id": gid("Ci::Pipeline", one_["id"]), "iid": str(one_["iid"]), "sha": one_["sha"], "ref": one_["ref"], "status": one_["status"].upper(), "source": one_["source"], "path": f"/{path}/-/pipelines/{one_['id']}", "createdAt": one_["created_at"], "updatedAt": one_["updated_at"]}
                for one_ in page["nodes"]
            ]}
        return dumped(found)

    def list_merge_requests(self, url: str | None = None, project_id: str | None = None, group_id: str | None = None, scope: str | None = None, search: str | None = None, first: int | None = None, after: str | None = None, **given) -> str:
        names = {"created_by_me": "author_username", "assigned_to_me": "assignee_username", "review_requested": "reviewer_username"}
        alone = not (url or project_id or group_id)
        if alone and not scope:
            raise ToolError("Validation error: Provide exactly one of: url, project_id, or group_id. To list your own merge requests across all projects, omit all three and set scope.")
        if alone and names[scope] in given:
            raise ToolError(f"Validation error: {names[scope]} cannot be combined with scope {scope} unless url, project_id, or group_id is given")
        given = ({names[scope]: self.me} if scope else {}) | given
        wildcard, wanted = given.get("reviewer_wildcard_id"), [title.strip() for title in given.get("labels", "").split(",") if title.strip()]
        if wildcard and "reviewer_username" in given:
            raise ToolError("Validation error: reviewer_wildcard_id cannot be combined with reviewer_username or scope review_requested")
        kind, path = ("group", "") if alone else self.parent(url, project_id, group_id)
        found = [
            (where, mr) for where, mr in self.every(self.within(kind, path), "merge_requests")
            if given.get("state", "all") in ("all", mr["state"]) and self.same(given.get("author_username"), [mr["author"]]) and self.same(given.get("assignee_username"), mr.get("assignees", [])) and self.same(given.get("reviewer_username"), mr.get("reviewers", []))
            and wildcard in (None, "ANY" if mr.get("reviewers") else "NONE") and all(self.same(title, mr.get("labels", [])) for title in wanted) and given.get("milestone") in (None, self.milestones(where).get(mr.get("milestone"), {}).get("title"))
            and (kind == "project" or not self.projects[where].get("archived"))
        ]
        page = paged(sorted(self.matching(found, search, self.words_of), key=lambda pair: (pair[1]["created_at"], pair[1]["id"]), reverse=True), lambda pair: pair[1]["id"], first, after)
        rows = [self.merge_fields(where, mr) | {"labels": sorted(mr.get("labels", []))} | ({} if kind == "project" else {"project": {"id": gid("Project", self.projects[where]["id"]), "fullPath": where}}) for where, mr in page["nodes"]]
        return dumped(page | {"nodes": rows})

    def save_merge_request(self, project_id: str, merge_request_iid: int | None = None, **given) -> str:
        path = self.project(project_id=project_id)
        project, branches = self.projects[path], self.projects[path]["branches"]
        if merge_request_iid:
            mr = self.target(None, path, merge_request_iid)[1]
            if set(given) & {"source_branch"}:
                raise ToolError("Validation error: source_branch is not valid for update: the source branch of a merge request cannot be changed")
            self.allowed(path, 0 if mr["author"] == self.me and set(given) <= {"title", "description", "state_event"} else DEVELOPER, "change a merge request")
        else:
            if wrong := [key for key in ("add_labels", "remove_labels", "state_event", "discussion_locked") if key in given]:
                raise ToolError(f"Validation error: These fields only apply when updating: {', '.join(wrong)}. Provide merge_request_iid to update, or remove them to create a merge request.")
            if not {"title", "source_branch", "target_branch"} <= set(given):
                raise ToolError("Validation error: Cannot determine operation. Provide merge_request_iid to update an existing merge request, or title, source_branch, target_branch to create a new one.")
            self.allowed(path, DEVELOPER, "create a merge request")
            mr = {"author": self.me, "state": "opened", "source_branch": given["source_branch"], "target_branch": given["target_branch"]}
        changes = {key: given[key] for key in ("target_branch", "description", "remove_source_branch", "squash") if key in given}
        no_actions(given.get("description"), "description")
        if "title" in given:
            changes["title"] = self.titled(given["title"])
        if "discussion_locked" in given:
            changes["locked"] = given["discussion_locked"]
        for what, ids in (("assignees", "assignee_ids"), ("reviewers", "reviewer_ids")):
            if what in given or ids in given:
                changes[what] = self.people(path, mr, given.get(what), given.get(ids), what)
        if {"milestone", "milestone_id"} <= set(given):
            raise ToolError("Validation error: Provide milestone or milestone_id, not both")
        if "milestone" in given or "milestone_id" in given:
            changes["milestone"] = None if given.get("milestone_id") == 0 else self.milestone_id(path, given.get("milestone_id"), given.get("milestone"))
        if {"labels", "add_labels", "remove_labels"} & set(given):
            new, gone = self.label_titles(path, given.get("labels", []) + given.get("add_labels", []), make=True), {title.casefold() for title in given.get("remove_labels", [])}
            old = [] if "labels" in given else mr.get("labels", [])
            changes["labels"] = [title for title in self.scoped([title for title in old if title not in new] + new) if title.casefold() not in gone]
        event, after = given.get("state_event"), mr | changes
        if event and mr["state"] != {"close": "opened", "reopen": "closed"}[event]:
            raise ToolError(f"Tool execution failed: a merge request that is {mr['state']} cannot be {event}{'d' if event == 'close' else 'ed'}")
        if event == "reopen" and after.get("locked"):
            raise ToolError("Tool execution failed: its discussion is locked, and must be unlocked before it is reopened")
        opens = event == "reopen" or mr["state"] == "opened" and event != "close"
        if missing := [after[key] for key in ("source_branch", "target_branch") if after[key] not in branches and (opens or key in changes)]:
            raise ToolError(f"Tool execution failed: the branch {missing[0]} does not exist in {path}")
        if after["source_branch"] == after["target_branch"]:
            raise ToolError("Tool execution failed: You can't use same project/branch for source and target")
        if "target_branch" in changes and mr["state"] != "opened" and changes["target_branch"] != mr["target_branch"]:
            raise ToolError(f"Tool execution failed: the target of a merge request that is {mr['state']} cannot be changed")
        twin = next((one_ for one_ in project.get("merge_requests", []) if one_ is not mr and one_["state"] == "opened" and all(one_[key] == after[key] for key in ("source_branch", "target_branch"))), None)
        if opens and twin:
            raise ToolError(f"Tool execution failed: Another open merge request already exists for this source branch: !{twin['iid']}")
        if merge_request_iid and not changes and not event:
            raise ToolError("Validation error: nothing to change: provide a field to set")
        for title in changes.get("labels", []):
            if title not in self.labels(path):
                project.setdefault("labels", {})[title] = {"id": self.fresh(), "color": "#6699cc"}
        if not merge_request_iid:
            items = project.setdefault("merge_requests", [])
            mr |= {"id": self.fresh(), "iid": max([one_["iid"] for one_ in items], default=0) + 1, "created_at": self.now}
            items.append(mr)
        if event == "close":
            base, head = self.ends(path, mr)
            self.shut(mr, base or head, head)
        elif event:
            mr["state"] = "opened"
            for key in ("closed_at", "head_sha", "base_sha"):
                del mr[key]
        self.keep(mr, changes)
        mr["updated_at"] = self.now
        return f"Merge request {'updated' if merge_request_iid else 'created'} successfully via save_merge_request. {dumped(self.rest_merge(path, mr))}"

    def accept_merge_request(self, sha: str, url: str | None = None, project_id: str | None = None, merge_request_iid: int | None = None, squash: bool | None = None, commit_message: str | None = None, squash_commit_message: str | None = None, should_remove_source_branch: bool | None = None) -> str:
        path, mr = self.target(url, project_id, merge_request_iid)
        if "source_branch" not in mr:
            raise ToolError("Validation error: Invalid merge request URL")
        answer = {"merge_request_url": self.link(path, mr)}
        if mr["state"] == "merged":
            return dumped({"status": "already_merged"} | answer)
        if self.projects[path].get("archived") or not self.can_push(path, mr["target_branch"], merging=True):
            raise ToolError(f"Tool execution failed: you don't have permission to merge into {mr['target_branch']} of {path}")
        status = self.status(path, mr)
        if sha != self.ends(path, mr)[1]:
            raise ToolError("The merge-head is not at the anticipated SHA: pass the current diffHeadSha of get_merge_request")
        if any(text is not None and not text.strip() for text in (commit_message, squash_commit_message)):
            raise ToolError("Validation error: a commit message can't be blank")
        options = {"squash": mr.get("squash", False) if squash is None else squash, "remove_source_branch": mr.get("remove_source_branch", False) if should_remove_source_branch is None else should_remove_source_branch}
        options = {key: value for key, value in (options | {"commit_message": commit_message, "squash_commit_message": squash_commit_message}).items() if value}
        if status != "MERGEABLE":
            raise ToolError(f"This branch cannot be merged: detailedMergeStatus is {status}")
        self.merge(path, mr, **options)
        return dumped({"status": "merging"} | answer)

    # Branches, files and commits

    def list_branches(self, id: str, search: str = "", page: int = 1, per_page: int = 20) -> str:
        path = self.project(project_id=id)
        project = self.projects[path]
        low, high = search.startswith("^"), search.endswith("$")
        text = search[low:len(search) - high].casefold()
        names = [name for name in sorted(project["branches"]) if text in name.casefold() and (not low or name.casefold().startswith(text)) and (not high or name.casefold().endswith(text))]
        commits, main, rows = self.by_sha(path), project["default_branch"], []
        for name in numbered(names, page, per_page):
            rule = self.protection(path, name)
            rows.append({
                "name": name, "commit": self.rest_commit(path, commits[project["branches"][name]]), "merged": name != main and project["branches"][name] in self.reached(path, project["branches"][main]), "protected": rule is not None,
                "developers_can_push": bool(rule) and rule["push"] == "developer", "developers_can_merge": bool(rule) and rule["merge"] == "developer", "can_push": not project.get("archived") and self.can_push(path, name), "default": name == main, "web_url": f"{SITE}{path}/-/tree/{name}",
            })
        return dumped(rows)

    def new_branch(self, path: str, name: str) -> None:
        if bad_ref(name) or len(name) > 255:
            raise ToolError(f"Validation error: Branch name is invalid: {name[:255]}")
        if clashes(dict.fromkeys([name, *self.projects[path]["branches"]])):
            raise ToolError(f"Tool execution failed: {name} cannot be made beside a branch whose name is the start of the other's, up to a slash")

    def add_branch(self, branch: str, ref: str, url: str | None = None, project_id: str | None = None) -> str:
        path = self.project(url, project_id)
        self.allowed(path, DEVELOPER, "add a branch")
        if branch in self.projects[path]["branches"]:
            raise ToolError("Branch already exists")
        self.new_branch(path, branch)
        sha = self.resolved(path, ref)
        self.projects[path]["branches"][branch] = sha
        return dumped({"branch": {"name": branch, "commit": {"id": gid("Commit", sha), "sha": sha}, "web_url": f"{SITE}{path}/-/tree/{branch}"}, "errors": []})

    def list_repository_tree(self, url: str | None = None, project_id: str | None = None, path: str = "", ref: str | None = None, recursive: bool = False, after: str | None = None) -> str:
        place = self.project(url, project_id)
        if not self.projects[place]["commits"]:
            return dumped({"entries": [], "pageInfo": {"hasNextPage": False, "endCursor": None}})
        tree, inside = self.tree(place, self.resolved(place, ref)), f"{path.strip('/')}/" if path.strip("/") else ""
        found = [(kind, name) for kind, names in (("tree", folders(tree)), ("blob", tree)) for name in sorted(names) if name.startswith(inside) and (recursive or "/" not in name[len(inside):])]
        if not found and (inside or tree):
            raise ToolError(f"Path '{path}' not found at ref '{ref or 'HEAD'}': it does not exist or is a file, not a directory. Provide a directory path relative to the repository root, or omit path to list the root.")
        page = paged(found, lambda pair: pair[1], 100, after)
        rows = []
        for kind, name in page["nodes"]:
            content = tree[name] if kind == "blob" else dumped({other: tree[other] for other in tree if other.startswith(f"{name}/")})
            data = content.encode() if isinstance(content, str) else dumped([name, content]).encode()
            rows.append({"id": hashlib.sha1(f"{kind} {len(data)}\0".encode() + data).hexdigest(), "name": name.rpartition("/")[2], "type": kind, "path": name} | ({"mode": "100644"} if kind == "blob" else {}))
        return dumped({"entries": rows, "pageInfo": page["pageInfo"]})

    def get_repository_file(self, url: str | None = None, project_id: str | None = None, file_path: str | None = None, ref: str | None = None, offset: int = 0, limit: int = 500) -> str:
        if url:
            place, _, rest = self.address(url).partition("/-/")
            place, rest = self.project(project_id=place), re.sub("^(blob|raw|blame)/", "", rest)
            linked = next((name for name in sorted([*self.projects[place]["branches"], *self.projects[place].get("tags", {})], key=len, reverse=True) if rest.startswith(f"{name}/")), rest.partition("/")[0])
            if project_id and self.space("project", project_id) != place or ref and ref != linked or file_path and file_path.lstrip("/") != rest[len(linked) + 1:]:
                raise ToolError("Validation error: Project, ref or file path mismatch: url contains another. Provide url alone")
            ref, file_path = linked, rest[len(linked) + 1:]
        elif not (project_id and file_path and ref):
            raise ToolError("Validation error: Provide either url, or project_id, file_path, and ref")
        else:
            place = self.project(project_id=project_id)
        name = (file_path or "").strip().removeprefix("/")
        found = self.tree(place, self.resolved(place, ref)).get(name)
        if found is None:
            raise ToolError(f"File '{name}' does not exist at ref '{ref}'. The path must be relative to the repository root. Do not retry the same path; use the search tool with scope 'blobs' to locate the file.")
        if not isinstance(found, str):
            raise ToolError(f"File '{name}' is binary and cannot be returned as text. Size: {found['size']} bytes.")
        rows, more = lines(found), None
        window = rows[offset:offset + limit]
        while len("".join(window).encode()) > 32768 and len(window) > 1:
            window.pop()
        end = offset + len(window)
        if not window and rows:
            more = f"Offset {offset} is past the end of the file ({len(rows)} lines). Call again with an offset below {len(rows)}."
        elif end < len(rows):
            more = f'File truncated. Remaining lines: {len(rows) - end}. To view more, call again with {{"offset": {end}, "limit": {limit}}}.'
        metadata = {"total_lines": len(rows), "returned_lines": {"start": offset + 1, "end": end} if window else None, "truncated": len(window) < len(rows), "size_bytes": len(found.encode())}
        return dumped({"path": name, "ref": ref, "metadata": metadata, "content": "".join(window)} | ({"system_instruction": more} if more else {}))

    def commit_fields(self, path: str, commit: dict) -> dict:
        return {"id": gid("Commit", commit["sha"]), "sha": commit["sha"], "shortId": commit["sha"][:8], "title": commit["message"].strip().split("\n")[0], "authorName": self.signed(commit)[0], "authoredDate": commit["at"], "webUrl": f"{SITE}{path}/-/commit/{commit['sha']}"}

    def diff_of(self, path: str, commit: dict) -> list[dict]:
        return compared(self.tree(path, next(iter(commit["parents"]), None)), self.tree(path, commit["sha"]))

    def touches(self, path: str, commit: dict, name: str) -> bool:
        """Whether a commit changes a file or folder, a merge only when it differs from all it merges."""
        files = {file for file in commit["files"] if file == name or file.startswith(f"{name}/")}
        return bool(files) and all(any(self.tree(path, parent).get(file) != self.tree(path, commit["sha"]).get(file) for file in files) for parent in commit["parents"][1:])

    def list_commits(self, url: str | None = None, project_id: str | None = None, ref_name: str | None = None, author: str = "", path: str | None = None, since: str | None = None, until: str | None = None, order: str | None = None, first_parent: bool = False, with_stats: bool = False, after: str | None = None, first: int | None = None) -> str:
        if with_stats and (first or 0) > 10:
            raise ToolError("Validation error: first must be 10 or less when with_stats is set")
        place, commits = self.project(url, project_id), []
        low, high, name = moment("since", since), moment("until", until), (path or "").strip("/")
        if self.projects[place]["commits"]:
            head, known = self.resolved(place, ref_name), self.by_sha(place)
            shas, sha = set() if first_parent else self.reached(place, head), head
            while first_parent and sha:
                shas.add(sha)
                sha = next(iter(known[sha]["parents"]), None)
            commits = [
                commit for commit in self.newest(place, shas)
                if (not low or at(commit["at"]) >= low) and (not high or at(commit["at"]) <= high) and author.casefold() in "{} <{}>".format(*self.signed(commit)).casefold() and (not name or self.touches(place, commit, name))
            ]
        page = paged(commits, lambda commit: commit["sha"], first or (10 if with_stats else 20), after)
        rows = [self.commit_fields(place, commit) | {"committedDate": commit["at"]} for commit in page["nodes"]]
        if with_stats:
            rows = [row | {"diffStatsSummary": {key: value for key, value in totals(self.diff_of(place, commit)).items() if key != "changes"}} for row, commit in zip(rows, page["nodes"])]
        return dumped(page | {"nodes": rows})

    def get_commit(self, url: str | None = None, project_id: str | None = None, commit_sha: str | None = None, include: list = [], diff_detail: str = "stats") -> str:  # noqa: B006
        if bool(url) == bool(project_id or commit_sha) or not url and not (project_id and commit_sha):
            raise ToolError("Validation error: Provide either url, or project_id and commit_sha, not both")
        if url:
            linked = re.fullmatch(r"(.+?)/-/commit/([0-9a-f]{7,40})", self.address(url))
            if not linked:
                raise ToolError(f"Validation error: Invalid commit URL: {url[:200]}")
            project_id, commit_sha = linked[1], linked[2]
        path = self.project(project_id=project_id)
        commit = self.by_sha(path)[self.resolved(path, commit_sha)]
        (name, email), title, author = self.signed(commit), commit["message"].strip().split("\n")[0], commit["author"]
        found = self.commit_fields(path, commit) | {
            "fullTitle": title, "message": commit["message"], "description": commit["message"].strip()[len(title):].strip(), "authorEmail": email, "committerName": name, "committerEmail": email, "committedDate": commit["at"], "author": self.person(author) if isinstance(author, str) else None,
        }
        if "diff" in include:
            changed = self.diff_of(path, commit)
            found |= {"diffs": patches(changed)} if diff_detail == "full_patch" else {"diffStatsSummary": totals(changed), "diffStats": stats(changed)}
        return dumped(found)

    def add_commit(self, branch: str, commit_message: str, actions: list, url: str | None = None, project_id: str | None = None, start_branch: str | None = None, start_sha: str | None = None) -> str:
        path = self.project(url, project_id)
        self.allowed(path, DEVELOPER, "commit")
        project = self.projects[path]
        if start_branch and start_sha:
            raise ToolError("Validation error: Provide start_branch or start_sha, not both, and no other project to start from: there are no forks here")
        if not commit_message.strip():
            raise ToolError("Validation error: You must provide a commit message")
        if branch in project["branches"]:
            head = project["branches"][branch]
            if start_sha or start_branch and start_branch != branch:
                raise ToolError(f"A branch called '{branch}' already exists. Switch to that branch in order to make changes")
        else:
            self.new_branch(path, branch)
            if project["commits"] and not (start_branch or start_sha) or not project["commits"] and branch != project["default_branch"]:
                raise ToolError("You can only create or edit files when you are on a branch: give start_branch to make this one" if project["commits"] else f"The repository is empty: commit to {project['default_branch']} first")
            head = self.resolved(path, start_branch or start_sha) if project["commits"] else None
        if not self.can_push(path, branch):
            raise ToolError(f"You are not allowed to push into this branch: {branch} is protected. Commit to a new branch and open a merge request")
        tree = dict(self.tree(path, head))
        for action in actions:
            self.act(tree, action)
        if clashes(tree):
            raise ToolError("Tool execution failed: a file cannot have the path of a folder")
        sha = self.commit(path, [head] if head else [], tree, commit_message)
        self.move(path, branch, sha)
        return dumped({"commit": {"id": gid("Commit", sha), "sha": sha, "shortId": sha[:8], "webUrl": f"{SITE}{path}/-/commit/{sha}"}, "errors": []})

    @staticmethod
    def act(tree: dict, action: dict) -> None:
        """One action of a commit."""
        kind, name, content, partial = action["action"], action["file_path"].removeprefix("/"), action.get("content"), {"old_str", "new_str"} & set(action)
        source = (action.get("previous_path") or "").removeprefix("/") if kind == "move" else name
        if bad_path(name):
            raise ToolError(f"Validation error: invalid path: {name[:200]!r}")
        if kind in ("create", "move") and name in tree:
            raise ToolError(f"A file with this name already exists: {name}")
        if kind != "create" and source not in tree:
            raise ToolError(f"A file with this name doesn't exist: {source}")
        if partial and (len(partial) < 2 or kind != "update" or content):
            raise ToolError("Validation error: Partial edits are only for update actions, with both old_str and new_str, as text and without content")
        if kind == "update" and not partial and not content:
            raise ToolError("Validation error: Provide content, or old_str and new_str, for an update action")
        if partial:
            if not isinstance(tree[name], str):
                raise ToolError(f"File '{name}' is binary and cannot be partially edited")
            content = replaced(tree[name], action["old_str"], action["new_str"], f"'{name}'")
        old = tree.pop(source, None)
        if kind != "delete":
            tree[name] = old if kind == "move" and content is None else content or ""

    # Pipelines and jobs

    def list_pipelines(self, id: str, ref: str | None = None, status: str | None = None, source: str | None = None, created_after: str | None = None, created_before: str | None = None, order_by: str = "id", sort: str = "desc", page: int = 1, per_page: int = 20) -> str:
        path = self.project(project_id=id)
        low, high = moment("created_after", created_after), moment("created_before", created_before)
        found = [one_ for one_ in self.projects[path].get("pipelines", []) if ref in (None, one_["ref"]) and status in (None, one_["status"]) and source in (None, one_["source"]) and (not low or at(one_["created_at"]) >= low) and (not high or at(one_["created_at"]) <= high)]
        found.sort(key=lambda one_: (one_[order_by], one_["id"]), reverse=sort == "desc")
        return dumped([
            {key: one_[key] for key in ("id", "iid")} | {"project_id": self.projects[path]["id"]} | {key: one_[key] for key in ("sha", "ref", "status", "source", "created_at", "updated_at")} | {"web_url": f"{SITE}{path}/-/pipelines/{one_['id']}", "name": one_.get("name")}
            for one_ in numbered(found, page, per_page)
        ])

    @staticmethod
    def job_fields(path: str, job: dict) -> dict:
        return {key: job[key] for key in ("id", "name", "status", "stage")} | {"allow_failure": job.get("allow_failure", False), "web_url": f"{SITE}{path}/-/jobs/{job['id']}"}

    def get_pipeline(self, id: str, pipeline_id: int, include: list = [], job_status: str | None = None, first: int | None = None, after: str | None = None) -> str:  # noqa: B006
        path = self.project(project_id=id)
        pipeline = next((one_ for one_ in self.projects[path].get("pipelines", []) if one_["id"] == pipeline_id), None)
        if not pipeline:
            raise ToolError("Pipeline not found or inaccessible")
        found, facet = {key: pipeline[key] for key in ("id", "status", "ref", "sha", "source")} | {"web_url": f"{SITE}{path}/-/pipelines/{pipeline_id}"}, next(iter(include), None)
        if facet:
            page = paged([job for job in pipeline.get("jobs", []) if facet == "jobs" and job_status in (None, job["status"])], by_id, first, after)
            found[facet] = [self.job_fields(path, job) for job in page["nodes"]]
            found["page_info"] = {"has_next_page": page["pageInfo"]["hasNextPage"], "end_cursor": page["pageInfo"]["endCursor"]}
        return dumped(found | ({"poll_after_seconds": 30} if pipeline["status"] not in ENDED else {}))

    def get_job(self, id: str, job_id: int, include: list = [], byte_offset: int | None = None, byte_limit: int = 512000, **given) -> str:  # noqa: B006
        path = self.project(project_id=id)
        job = next((job for one_ in self.projects[path].get("pipelines", []) for job in one_.get("jobs", []) if job["id"] == job_id), None)
        if not job:
            raise ToolError("Job not found or inaccessible")
        found, tail = self.job_fields(path, job), given.get("from") == "end"
        if "log" in include:
            if tail and byte_offset is not None:
                raise ToolError("Validation error: byte_offset cannot be combined with from: end")
            log = job.get("log", "").encode()
            start = max(len(log) - byte_limit, 0) if tail else min(byte_offset or 0, len(log))
            end, more = min(start + byte_limit, len(log)), None
            if tail and start:
                before = max(start - byte_limit, 0)
                more = f'Read earlier log bytes with {{"from": "start", "byte_offset": {before}, "byte_limit": {start - before}}}. To keep reading backwards, lower byte_offset by byte_limit each call, down to 0.'
            elif end < len(log):
                more = f'Log truncated. Remaining: {len(log) - end} bytes. Call again with {{"byte_offset": {end}}}.'
            found["log"] = {"metadata": {"total_bytes": len(log), "returned": {"start": start, "end": end}, "truncated": end < len(log)}, "content": log[start:end].decode(errors="replace")} | ({"system_instruction": more} if more else {})
        return dumped(found)
