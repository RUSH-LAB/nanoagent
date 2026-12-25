"""GitHub, through GitHub's own connector.

The tools, their schemas (connector.json, 31 of its tools/list), what they return and their errors are those of
https://github.com/github/github-mcp-server at v2.4.2, commit 8cdb812 (pkg/github/, pkg/errors/, pkg/sanitize/; MIT, see
LICENSE), as a client of MCP before 2026-07-28 meets them: JSON texts, no output schemas. Whole REST objects have the
fields, in the order, of its library github.com/google/go-github v92.0.0. connector.json leaves out the tools' icons and
the forms (_meta.ui). Not here, and refused by name where a tool could ask for them: releases, tags as objects,
notifications, stars, teams' and people's lists, statuses and custom fields of issues, minimal_output false, and the
searches' reactions, interactions, locked, has, parent-issue, language (of issues), topics, size (of repositories) and counts
of good-first and help-wanted issues.

What GitHub itself does follows its documentation, under https://docs.github.com/en/:

  * organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/
    repository-roles-for-an-organization: who may do what (the role moderate is not here). rest/: which objects hold which
    fields, and what is dropped in silence: the labels, assignees, milestone and type someone without the right gives an issue;
  * issues/tracking-your-work-with-issues/: closing with keywords, which count in a pull request into the default branch and
    in a commit on it, and close pull requests too; assignees, those who commented among them; sub-issues;
  * repositories/configuring-branches-and-merges-in-your-repository/: merging, squashing, rebasing, which drops empty commits;
    protected branches, whose rules do not hold for administrators but with ``enforce_admins`` ("Do not allow bypassing");
  * pull-requests/: three-dot diffs, reviews; communities/: locked conversations, where nobody can react;
  * search-github/: words and qualifiers, 256 characters, five operators, 1,000 results, code on the default branch only, of
    no archived repository, and of a fork only when it is asked for and has more stars than its parent.

Files, folders and commits have the SHA git gives them.

Where neither settles anything, the choice made here is this:

  * now is the start of the run's date, UTC, and whatever a call changes is dated so;
  * search_issues, which GitHub answers by meaning, finds the issues with at least one of the words (not SMALL ones), those
    with more of them first; every other search needs all of its words, whole, whatever their case and accents, 1,234 being
    1234; -word leaves a word out, as NOT does; in names of repositories a last word may be cut short;
  * the best match is the most starred repository, and else the newest; branches are listed by name;
  * an unknown label given to an issue is made, in grey, by the write role, and refused to triage, which may give labels but
    not make them; triage edits no title or body of others, as the roles say, though rest/issues lets it edit an issue;
  * anyone with a role in the repository, read too, can be assigned: the page on assignees leaves out readers from outside
    the organization, and that on roles does not;
  * a pull request is opened by who can push to its head, a member of the organization or not; its author may edit it, make
    it a draft and close it, but reopen it only when they closed it, as the roles say of issues;
  * a keyword closes only what the account could close itself, and may be followed by the address of an issue;
  * a team that was asked for a review is asked no more once a member has given one;
  * the state of a pull request that only its branch's protection holds up is blocked, for administrators too; a branch need
    not be up to date, and a review stays valid after a push;
  * review:required finds pull requests that still lack approvals their branch asks for;
  * get_file_contents gives its message and the file, two parts in the real one, as one text, bytes as base64;
  * a diff is a smallest one, without the function's name after @@: where lines repeat and several are as small, git may take
    another, and now and then merge what conflicts here, or the reverse; a file moved unchanged is renamed, one moved and
    changed is removed and added; every file is an ordinary one (100644);
  * a squashed commit is by the pull request's author, any other commit by the account; none is signed;
  * a reply to a review comment makes no review of its own;
  * a thread's line follows the file as it changes, and the thread is outdated once that line itself changes;
  * a fork has the nine labels of a new repository and its issues turned on; a repository is not forked into its own account,
    nor a private one of an organization;
  * the wording of refusals about roles, protected branches, conflicts and searches; node ids, cursors and pictures.

The data file: ``user``, the login of the account; ``users``; ``commits``; ``repositories``; maybe ``orgs``. Every ``id`` but a
commit's is a whole number, each used once in the file. Every time is UTC (2026-12-21T09:14:05Z) and not after now. DATA has
all fields; those that need words:

  * an organization has ``members``, {login: "admin" or "member"}, and ``teams``;
  * ``commits`` is one list for all repositories, parents first. A commit's ``id`` is any text, its ``author`` a login or
    {name, email}, as is its ``committer`` (else the author), with ``committed``, that one's time (else ``at``); its ``files``
    are those it changes from its first parent: {path: text, or {"base64": ...}, or null for one deleted};
  * a repository's ``branches`` and ``tags`` are {name: a commit's id}; ``collaborators`` is {login: a ROLES}, in a person's
    repository all write; ``protected`` is {branch: {approvals, checks, enforce_admins}}; ``stars`` and ``forks`` count
    everyone, not just those in the file; ``fork_of`` is "owner/name";
  * an issue's ``labels`` are names, its ``milestone`` a number, its ``sub_issues`` ids, in order; a reaction is {id, user, content};
    closed, it has ``closed_at`` and ``closed_by``. ``updated`` is there when it is later than all else in it;
  * a pull request is an issue with ``pull``: {head, base}, branches, and ``head_repository`` when the head is in a fork. Closed,
    it also has ``head_commit`` and ``base_commit``, where the two were; merged, ``merge_commit`` and ``merged_by``;
  * a review thread's ``commit`` is the one its line was in, and its ``base`` the one that commit was compared with, where the
    two branches parted; ``side`` is LEFT for the old file; without ``line`` it is on the file. A review's ``commit`` must be
    one the head branch has: whether it was already in the base when it was reviewed cannot be told later.

What calls leave in it is in the same form, and loads again: a new commit's id is its SHA, any other new id is above them all.
"""

import base64
import binascii
import functools
import hashlib
import heapq
import json
import math
import re
import unicodedata
from bisect import bisect_left
from collections import Counter
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import NamedTuple

from apps import App, ToolError, problem

SITE, API = "https://github.com/", "https://api.github.com/"
ROLES = ("read", "triage", "write", "maintain", "admin")
READ, TRIAGE, WRITE, _, ADMIN = range(1, 6)
EMOJI = ("+1", "-1", "laugh", "confused", "heart", "hooray", "rocket", "eyes")
VERDICTS = {"APPROVE": "APPROVED", "REQUEST_CHANGES": "CHANGES_REQUESTED", "COMMENT": "COMMENTED"}
PASSED = ("success", "neutral", "skipped")
# The languages of files, by what their names end in, and of those that do not count for a repository's.
LANGUAGES = dict(
    pair.split(":")
    for pair in (
        "c:C h:C cc:C++ cpp:C++ hpp:C++ cs:C# css:CSS dart:Dart ex:Elixir go:Go hs:Haskell html:HTML java:Java jl:Julia js:JavaScript jsx:JavaScript mjs:JavaScript kt:Kotlin lua:Lua "
        "php:PHP pl:Perl ps1:PowerShell py:Python r:R rb:Ruby rs:Rust scala:Scala scss:SCSS sh:Shell swift:Swift tex:TeX ts:TypeScript tsx:TypeScript vue:Vue"
    ).split()
) | {"ipynb": "Jupyter Notebook"}
OTHERS = dict(pair.split(":") for pair in "csv:CSV json:JSON md:Markdown sql:SQL toml:TOML txt:Text xml:XML yaml:YAML yml:YAML".split())
# The labels of a new repository (docs.github.com/en/issues/using-labels-and-milestones-to-track-work/managing-labels).
LABELS = (
    ("bug", "d73a4a", "Something isn't working"), ("documentation", "0075ca", "Improvements or additions to documentation"), ("duplicate", "cfd3d7", "This issue or pull request already exists"),
    ("enhancement", "a2eeef", "New feature or request"), ("good first issue", "7057ff", "Good for newcomers"), ("help wanted", "008672", "Extra attention is needed"),
    ("invalid", "e4e669", "This doesn't seem right"), ("question", "d876e3", "Further information is requested"), ("wontfix", "ffffff", "This will not be worked on"),
)
SMALL = set("a an and are as at be by for from how i in is it of on or that the this to was we what when where which who why with".split())
# A keyword and the issue or pull request it closes, by its number, by a repository and a number, or by its address.
CLOSES = re.compile(r"(?<![\w-])(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?):?\s+(?:([\w.-]+/[\w.-]+)?#|https://github\.com/([\w.-]+/[\w.-]+)/(?:issues|pull)/)(\d{1,9})(?!\w)", re.ASCII | re.IGNORECASE)
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?(?:\[bot\])?", re.ASCII)
NAME = re.compile(r"(?!\.{1,2}$)[\w.-]{1,100}", re.ASCII)
SHA = re.compile(r"[0-9a-f]{40}", re.ASCII)
TOPIC = re.compile(r"[a-z0-9-]{1,50}", re.ASCII)
COLOR = re.compile(r"[0-9a-fA-F]{6}", re.ASCII)
TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,9})?(?:Z|[+-]\d\d:\d\d)", re.ASCII)
# What the connector takes out of every text, but for variation selectors that follow nothing.
INVISIBLE = re.compile("[\u200b\u200c\u200e\u200f\u061c\u00ad\ufeff\u180e\u202a-\u202e\u2060-\u2064\u2066-\u2069\U000e0001\U000e0020-\U000e007f]")
CJK = "\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af"
WORD = re.compile(rf"[{CJK}]|[^\W{CJK}]+")
TOKEN = re.compile(r'[()]|(-?)([A-Za-z][A-Za-z-]*):((?:"[^"]*"|[^\s"()])+)|-?"[^"]*"?|[^\s()"]+')


def data_schema() -> dict:
    text, flag, whole = {"type": "string"}, {"type": "boolean"}, {"type": "integer"}
    texts = {"type": "array", "items": text}

    def record(required: dict, **optional: dict) -> dict:
        return {"type": "object", "properties": required | optional, "required": list(required), "additionalProperties": False}

    def listed(item: dict) -> dict:
        return {"type": "array", "items": item}

    def keyed(item: dict) -> dict:
        return {"type": "object", "additionalProperties": item}

    def one(*values: str) -> dict:
        return {"enum": list(values)}

    reactions = listed(record({"id": whole, "user": text, "content": one(*EMOJI)}))
    comment = record({"id": whole, "user": text, "at": text, "body": text}, updated=text, reactions=reactions)
    said = record({"id": whole, "user": text, "at": text, "body": text}, updated=text, reactions=reactions, review=whole)
    side, person = one("LEFT", "RIGHT"), {"anyOf": [text, record({"name": text, "email": text})]}
    pull = record(
        {"head": text, "base": text},
        head_repository=text,
        draft=flag,
        maintainer_can_modify=flag,
        head_commit=text,
        base_commit=text,
        merge_commit=text,
        merged_by=text,
        reviewers=texts,
        team_reviewers=texts,
        reviews=listed(record({"id": whole, "user": text, "state": one("PENDING", "DISMISSED", *VERDICTS.values()), "at": text, "commit": text}, body=text)),
        threads=listed(record({"id": whole, "path": text, "commit": text, "base": text, "comments": listed(said)}, side=side, line=whole, start_side=side, start_line=whole, resolved=flag)),
    )
    issue = record(
        {"id": whole, "number": whole, "title": text, "body": text, "user": text, "at": text},
        updated=text,
        state=one("open", "closed"),
        state_reason=one("completed", "not_planned", "duplicate", "reopened"),
        duplicate_of=whole,
        closed_at=text,
        closed_by=text,
        locked=flag,
        labels=texts,
        assignees=texts,
        milestone=whole,
        type=text,
        sub_issues=listed(whole),
        reactions=reactions,
        comments=listed(comment),
        pull=pull,
    )
    checked = {"description": text, "url": text}
    return record(
        {
            "user": text,
            "users": listed(
                record(
                    {"id": whole, "login": text, "created": text},
                    **dict.fromkeys(("name", "email", "bio", "company", "location", "blog", "twitter"), text),
                    followers=whole,
                    following=whole,
                )
            ),
            "commits": listed(
                record(
                    {"id": text, "parents": texts, "author": person, "at": text, "message": text, "files": keyed({"anyOf": [text, record({"base64": text}), {"type": "null"}]})},
                    committer=person,
                    committed=text,
                    statuses=listed(record({"context": text, "state": one("error", "failure", "pending", "success"), "at": text}, **checked)),
                    check_runs=listed(
                        record(
                            {"id": whole, "name": text, "status": one("queued", "in_progress", "completed")},
                            conclusion=one(*PASSED, "failure", "cancelled", "timed_out", "action_required", "stale"),
                            started=text,
                            completed=text,
                            url=text,
                        )
                    ),
                )
            ),
            "repositories": listed(
                record(
                    {"id": whole, "owner": text, "name": text, "private": flag, "created": text, "default_branch": text, "branches": keyed(text)},
                    description=text,
                    homepage=text,
                    topics=texts,
                    archived=flag,
                    fork_of=text,
                    stars=whole,
                    forks=whole,
                    collaborators=keyed(one(*ROLES)),
                    protected=keyed(record({}, approvals=whole, checks=texts, enforce_admins=flag)),
                    tags=keyed(text),
                    labels=listed(record({"id": whole, "name": text, "color": text}, description=text)),
                    milestones=listed(record({"id": whole, "number": whole, "title": text, "user": text, "at": text}, description=text, due=text, closed_at=text)),
                    issues=listed(issue),
                )
            ),
        },
        orgs=listed(
            record(
                {"id": whole, "login": text, "members": keyed(one("admin", "member"))},
                teams=listed(record({"slug": text, "members": texts})),
                issue_types=listed(record({"id": whole, "name": text}, description=text, color=text)),
            )
        ),
    )


DATA = data_schema()


# ----------------------------------------------------------------------------------------------------
# Go, as the connector's answers show it.


def dumped(value) -> str:
    """JSON as Go's json.Marshal writes it."""
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    for mark in "&<>\u2028\u2029":
        text = text.replace(mark, f"\\u{ord(mark):04x}")
    return text


def quoted(value: str) -> str:
    """A text as Go's %q writes it."""
    return json.dumps(value, ensure_ascii=False)


def kept(always: str, **fields) -> dict:
    """The fields Go's omitempty keeps: those that are not empty or zero, and those ``always`` names. ``name_`` is ``name``."""
    return {key.rstrip("_"): value for key, value in fields.items() if value or key in always.split()}


def chosen(items: list[dict], fields: list[str] | None) -> list[dict]:
    """The items with only ``fields``, as the connector filters them: through a map, whose keys Go sorts."""
    return [{key: item[key] for key in sorted(set(fields)) if key in item} for item in items] if fields else items


def whole(name: str, value) -> int:
    """A number as the connector reads one, given as a number or a text."""
    if isinstance(value, str) and re.fullmatch(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", value[:99], re.ASCII) and len(value) < 99:
        value = float(value) if re.search(r"[.eE]", value) else int(value)
    elif not isinstance(value, int | float) or isinstance(value, bool):
        raise ToolError(f"parameter {name} is not a valid number")
    if not math.isfinite(value) or value != int(value) or not -(2**63) <= value < 2**63:
        raise ToolError(f"parameter {name} is not a valid number")
    return int(value)


def content(text: str) -> str:
    """A text without what cannot be seen in it (sanitize.Content)."""
    return re.sub("(?<![^\\s\ufe00-\ufe0f\U000e0100-\U000e01ef])[\ufe00-\ufe0f\U000e0100-\U000e01ef]+", "", INVISIBLE.sub("", text))


def plain(text: str) -> str:
    """A title without tags, its angle brackets escaped (sanitize.PlainText)."""
    text = re.sub(r"<!--.*?-->|</?[A-Za-z][^>]*>", "", content(text), flags=re.DOTALL)
    return text.replace("<", "&lt;").replace(">", "&gt;")


class Failure:
    """How a request of a tool fails: ``what`` failed, and the REST request, or without one a GraphQL query."""

    def __init__(self, what: str, method: str = "", path: str = "", keeps: bool = False) -> None:
        self.what, self.method, self.path, self.keeps = what, method, path, keeps

    def __call__(self, status: int, message: str, *details: str) -> ToolError:
        if not self.path:
            text = message
        elif status == 422:
            text = "\n".join((message, *details))
        else:
            text = f"{self.method} {API}{self.path}: {status} {message} []"
        return ToolError(f"{self.what}: {text}", keeps=self.keeps)

    def missing(self, what: str) -> ToolError:
        return self(404, "Not Found" if self.path else f"Could not resolve to {what}.")

    def invalid(self, field: str, code: str = "invalid", message: str = "") -> ToolError:
        return self(422, "Validation Failed", f"{field} ({code})" + (f": {message}" if message else ""))


# ----------------------------------------------------------------------------------------------------
# Times.


def when(text: str) -> datetime | None:
    """The time an RFC 3339 text gives, None when it is none."""
    try:
        return datetime.fromisoformat(text).astimezone(UTC) if TIME.fullmatch(text) else None
    except (ValueError, OverflowError):
        return None


def day(text: str) -> datetime | None:
    try:
        return datetime.fromisoformat(text).replace(tzinfo=UTC) if re.fullmatch(r"\d{4}-\d\d-\d\d", text, re.ASCII) else None
    except ValueError:
        return None


def timestamp(name: str, text: str) -> datetime:
    """parseISOTimestamp: a time or a day."""
    if (found := when(text) or day(text)) is None:
        raise ToolError(f"{name}: invalid ISO 8601 timestamp: {text} (supported formats: YYYY-MM-DDThh:mm:ssZ or YYYY-MM-DD)")
    return found


# ----------------------------------------------------------------------------------------------------
# Git: a tree is {path: the file's bytes}.


class Commit(NamedTuple):
    record: dict
    sha: str
    parents: tuple[str, ...]
    tree: dict[str, bytes]
    folders: dict[str, str]


class Change(NamedTuple):
    """A file two trees differ in."""

    path: str
    status: str
    old: bytes
    new: bytes
    previous: str | None = None


def hashed(kind: str, body: bytes) -> str:
    return hashlib.sha1(f"{kind} {len(body)}\0".encode() + body).hexdigest()


@functools.lru_cache(maxsize=65536)
def blob(body: bytes) -> str:
    return hashed("blob", body)


def folders(tree: dict[str, bytes]) -> dict[str, str]:
    """The SHA of each folder of ``tree``, the root's being ""."""
    inside: dict[str, dict[str, tuple[str, str]]] = {"": {}}
    for path, body in tree.items():
        folder, _, name = path.rpartition("/")
        inside.setdefault(folder, {})[name] = ("100644", blob(body))
        while folder:
            folder = folder.rpartition("/")[0]
            inside.setdefault(folder, {})
    found = {}
    for folder in sorted(inside, key=lambda path: (path != "", path.count("/")), reverse=True):
        entries = sorted(inside[folder].items(), key=lambda entry: (entry[0] + "/" * (entry[1][0] == "40000")).encode())
        found[folder] = hashed("tree", b"".join(f"{mode} {name}\0".encode() + bytes.fromhex(sha) for name, (mode, sha) in entries))
        if folder:
            above, _, name = folder.rpartition("/")
            inside[above][name] = ("40000", found[folder])
    return found


def bad_path(path: str) -> bool:
    """Whether git or GitHub refuses the path of a file."""
    return any(part in ("", ".", "..") or part.lower() == ".git" for part in path.split("/")) or re.search(r"[\x00-\x1f\x7f\\]", path) is not None or len(path.encode()) > 4096


def clashes(names) -> bool:
    """Whether one of the paths is a folder of another."""
    names = set(names)
    return any(name[:at.start()] in names for name in names for at in re.finditer("/", name))


def bad_ref(name: str) -> bool:
    """Whether git refuses the name of a branch or tag (git-check-ref-format)."""
    return bool(re.search(r"[\x00-\x20\x7f~^:?*\[\\]|\.\.|@\{|//|^[/-]|[/.]$|(^|/)\.|\.lock(/|$)", name)) or name in ("", "@", "HEAD") or len(name.encode()) > 244


def text_of(body: bytes) -> str | None:
    """The text a file holds, None for one git calls binary or that is not UTF-8."""
    try:
        return None if b"\0" in body else body.decode()
    except UnicodeDecodeError:
        return None


def lines(body: bytes) -> list[bytes]:
    return re.findall(rb"[^\n]*\n|[^\n]+", body)


@functools.lru_cache(maxsize=4096)
def differences(old: bytes, new: bytes) -> tuple[tuple[int, int, int, int], ...]:
    """Where the lines of ``old`` and ``new`` differ, as (from, to) in the one and in the other: what is left between the
    lines of a longest common subsequence (Hunt and Szymanski)."""
    a, b = lines(old), lines(new)
    start, end = 0, 0
    while start < min(len(a), len(b)) and a[start] == b[start]:
        start += 1
    while end < min(len(a), len(b)) - start and a[-1 - end] == b[-1 - end]:
        end += 1
    places: dict[bytes, list[int]] = {}
    for place in range(len(b) - end - 1, start - 1, -1):
        places.setdefault(b[place], []).append(place)
    tails: list[int] = []
    chains: list[tuple] = []
    for left in range(start, len(a) - end):
        for right in places.get(a[left], ()):
            length = bisect_left(tails, right)
            chain = (left, right, chains[length - 1] if length else None)
            tails[length:length + 1], chains[length:length + 1] = [right], [chain]
    matched, chain = [(len(a) - end, len(b) - end)], chains[-1] if chains else None
    while chain:
        matched.append(chain[:2])
        chain = chain[2]
    found, at = [], (start, start)
    for left, right in reversed(matched):
        if at != (left, right):
            found.append((at[0], left, at[1], right))
        at = (left + 1, right + 1)
    return tuple(slid(a, b, found))


def slid(a: list[bytes], b: list[bytes], found: list[tuple]) -> list[tuple]:
    """The same differences where git has them: lines only added or only removed among equal ones are joined with others of
    their kind that they reach, put next to a difference of the other kind when they can be, and else as far down as they go."""
    out: list[tuple] = []
    ahead = found[::-1]
    while ahead:
        low, high, left, right = ahead.pop()
        above, below = out[-1] if out else (0, 0, 0, 0), ahead[-1] if ahead else (len(a), len(a), len(b), len(b))
        if low == high or left == right:
            body, first, last, other = (b, left, right, 0) if low == high else (a, low, high, 2)
            up = down = 0
            while low - up > above[1] and body[first - up - 1] == body[last - up - 1]:
                up += 1
            if out and low - up == above[1] and above[other] == above[other + 1]:
                out.pop()
                ahead.append((above[0], high - up, above[2], right - up))
                continue
            while high + down < below[0] and body[first + down] == body[last + down]:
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


def hunks(old: bytes, new: bytes) -> list[tuple[int, int, int, int, list]]:
    """The parts of a diff, with three lines around each difference: (from, to) in both, and the differences in it."""
    found: list = []
    total = len(lines(old))
    for change in differences(old, new):
        low, high, left, right = change
        before, after = min(3, low), min(3, total - high)
        if found and low - 3 <= found[-1][1]:
            found[-1][1], found[-1][3] = high + after, right + after
            found[-1][4].append(change)
        else:
            found.append([low - before, high + after, left - before, right + after, [change]])
    return [tuple(part) for part in found]


@functools.lru_cache(maxsize=4096)
def patch(old: bytes, new: bytes) -> tuple[int, int, str | None]:
    """The lines added, the lines deleted, and the diff, None between files that are not both text."""
    if text_of(old) is None or text_of(new) is None:
        return 0, 0, None
    a, b, out = lines(old), lines(new), []

    def told(mark: str, some: list[bytes]) -> None:
        out.extend(mark + line.decode().removesuffix("\n") + ("" if line.endswith(b"\n") else "\n\\ No newline at end of file") for line in some)

    def span(low: int, high: int) -> str:
        return f"{low + (high > low)}" + (f",{high - low}" if high - low != 1 else "")

    for low, high, left, right, changes in hunks(old, new):
        out.append(f"@@ -{span(low, high)} +{span(left, right)} @@")
        for start, end, first, last in changes:
            told(" ", a[low:start])
            told("-", a[start:end])
            told("+", b[first:last])
            low = end
        told(" ", a[low:high])
    return sum(last - first for _, _, first, last in differences(old, new)), sum(end - start for start, end, _, _ in differences(old, new)), "\n".join(out)


def changes(old: dict[str, bytes], new: dict[str, bytes]) -> list[Change]:
    """The files that differ from ``old`` to ``new``, by path."""
    gone = {path: body for path, body in old.items() if path not in new}
    found = []
    for path, body in sorted(new.items()):
        if path in old:
            found += [Change(path, "modified", old[path], body)] if old[path] != body else []
        elif body and (source := next((path for path, was in sorted(gone.items()) if was == body), None)):
            del gone[source]
            found.append(Change(path, "renamed", body, body, source))
        else:
            found.append(Change(path, "added", b"", body))
    return sorted([*found, *(Change(path, "removed", body, b"") for path, body in gone.items())])


def merged_text(base: bytes, ours: bytes, theirs: bytes) -> bytes | None:
    """The three-way merge of a file's lines, None when both sides change the same or neighbouring ones."""
    if None in map(text_of, (base, ours, theirs)):
        return None
    a, sides = lines(base), (lines(ours), lines(theirs))
    changed = sorted((low, high, side, sides[side][left:right]) for side, body in enumerate((ours, theirs)) for low, high, left, right in differences(base, body))
    out, at = [], 0
    while changed:
        low, high = changed[0][:2]
        group = []
        while changed and changed[0][0] <= high:
            group.append(changed.pop(0))
            high = max(high, group[-1][1])
        told = []
        for side in {part[2] for part in group}:
            text, place = [], low
            for start, end, which, lines_new in group:
                if which == side:
                    text += a[place:start] + lines_new
                    place = end
            told.append(text + a[place:high])
        if len(told) == 2 and told[0] != told[1]:
            return None
        out += a[at:low] + told[0]
        at = high
    return b"".join(out + a[at:])


def merged(base: dict[str, bytes], ours: dict[str, bytes], theirs: dict[str, bytes]) -> dict[str, bytes] | None:
    """The three-way merge of two trees, None for a conflict."""
    tree = {}
    for path in {*base, *ours, *theirs}:
        was, our, their = base.get(path), ours.get(path), theirs.get(path)
        if our == their or their == was:
            result = our
        elif our == was:
            result = their
        elif None in (our, their) or (result := merged_text(was or b"", our, their)) is None:
            return None
        if result is not None:
            tree[path] = result
    return None if clashes(tree) else tree


# ----------------------------------------------------------------------------------------------------
# Searches.


@functools.lru_cache(maxsize=65536)
def words(text: str) -> tuple[str, ...]:
    """The words of a text, without case and accents: "R&D, 1,234" is r, d, 1234."""
    bare = "".join(mark for mark in unicodedata.normalize("NFKD", text) if not unicodedata.combining(mark))
    return tuple(WORD.findall(re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", unicodedata.normalize("NFC", bare).casefold())))


def holds(text: str, term: tuple[str, ...], short: bool = False) -> bool:
    """Whether the words of ``term`` follow each other in ``text``, the last one maybe cut ``short``."""
    said = words(text)
    return any(
        said[at : at + len(term) - 1] == term[:-1] and (said[at + len(term) - 1].startswith(term[-1]) if short else said[at + len(term) - 1] == term[-1]) for at in range(len(said) - len(term) + 1)
    )


def ranged(value: str, read: Callable) -> Callable:
    """Whether a number or a time is in the range of a qualifier's value: 5, >5, >=5, <5, <=5, 5..9, 5..*. ``read`` gives
    the first and the last of what a value stands for, None when it is no value."""
    form = re.fullmatch(r"(>=|<=|>|<)?(.+?)(?:\.\.(.+))?", value, re.DOTALL)
    if form is None or (form[1] and form[3]):
        raise ValueError(value)
    ends = [None if end in (None, "*") else read(end) for end in (form[2], form[3])]
    if any(end is None and given not in (None, "*") for end, given in zip(ends, (form[2], form[3]), strict=True)):
        raise ValueError(value)
    first, last = ends
    if form[3]:
        return lambda item: item is not None and (first is None or first[0] <= item) and (last is None or item <= last[1])
    if first is None:
        return lambda item: item is not None
    low, high = first
    return {None: lambda item: item is not None and low <= item <= high, ">": lambda item: item is not None and item > high, ">=": lambda item: item is not None and item >= low,
            "<": lambda item: item is not None and item < low, "<=": lambda item: item is not None and item <= high}[form[1]]


def number(value: str) -> tuple[int, int] | None:
    return (int(value), int(value)) if re.fullmatch(r"\d{1,18}", value, re.ASCII) else None


def moment(value: str) -> tuple[datetime, datetime] | None:
    if found := when(value):
        return found, found
    try:
        return (found, found + timedelta(days=1, microseconds=-1)) if (found := day(value)) else None
    except OverflowError:
        return None


def parsed(query: str, term: Callable, text: Callable) -> Callable:
    """The test of a query: ``term(name, value)`` gives a qualifier's, ``text(words, negated)`` that of words. Several of
    repo:, user: and org: side by side ask for any of them, as several involves: do, everything else for all. A ValueError
    when it is no query."""
    tokens, at = [*TOKEN.finditer(query)], 0
    # Without an operator parentheses group nothing: they are those of a text, as in f().
    if not {"OR", "NOT"} & {found[0] for found in tokens}:
        tokens = [found for found in tokens if found[0] not in ("(", ")")]

    def ahead() -> str | None:
        return tokens[at][0] if at < len(tokens) else None

    def either(negated: bool, depth: int) -> Callable:
        nonlocal at
        options = [every(negated, depth)]
        while ahead() == "OR":
            at += 1
            options.append(every(negated, depth))
        return options[0] if len(options) == 1 else lambda item: any(option(item) for option in options)

    def every(negated: bool, depth: int) -> Callable:
        nonlocal at
        tests, groups = [], {}
        while ahead() not in (None, ")", "OR"):
            if ahead() == "AND":
                at += 1
            test, group = single(negated, depth)
            (groups.setdefault(group, []) if group else tests).append(test)
        if not tests and not groups:
            raise ValueError("an operator or parenthesis without a term")
        return lambda item: all(test(item) for test in tests) and all(any(test(item) for test in some) for some in groups.values())

    def single(negated: bool, depth: int) -> tuple[Callable, str]:
        nonlocal at
        if (token := ahead()) in (None, ")", "OR", "AND"):
            raise ValueError("an operator or parenthesis without a term")
        found = tokens[at]
        at += 1
        if token == "NOT":
            test, _ = single(not negated, depth)
            return lambda item: not test(item), ""
        if token == "(":
            if depth == 5:
                raise ValueError("more than five levels of parentheses")
            test = either(negated, depth + 1)
            if ahead() != ")":
                raise ValueError("a parenthesis that is not closed")
            at += 1
            return test, ""
        if found[2] and found[3][0] not in ":/":
            if found[1] and found[2].lower() == "no":
                raise ValueError("- does not go before no:")
            test = term(found[2].lower(), found[3])
            return (lambda item: not test(item), "") if found[1] else (test, {"repo": "where", "user": "where", "org": "where", "involves": "involves"}.get(found[2].lower(), ""))
        if not (said := words(token)):
            return lambda item: True, ""
        without = re.match(r'-["\w]', token) is not None
        test = text(said, negated != without)
        return (lambda item: not test(item)) if without else test, ""

    test = either(False, 0)
    if ahead() is not None:
        raise ValueError("a parenthesis that is not open")
    return test


def one_of(value: str, tests: dict[str, Callable]) -> Callable:
    if value.lower() not in tests:
        raise ValueError(f"{value} is not one of {', '.join(tests)}")
    return tests[value.lower()]


def yes(value: str, test: Callable) -> Callable:
    return one_of(value, {"true": test, "false": lambda item: not test(item)})


def counted(value: str, read: Callable) -> Callable:
    test = ranged(value, number)
    return lambda item: test(read(item))


def dated(value: str, read: Callable) -> Callable:
    test = ranged(value, moment)
    return lambda item: test(when(read(item) or ""))


class GitHub(App):
    # The connector reads some arguments its schemas do not allow: normalize_arguments does it all.
    checks_arguments = False
    # The highest id of the case's data; and the commits, by id, as they were last made.
    first: int | None = None

    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        state = self.state
        if wrong := problem(DATA, state, "the data", {}):
            raise ValueError(wrong)
        self.now = f"{self.today.isoformat()}T00:00:00Z"

        def need(right: bool, wrong: str) -> None:
            if not right:
                raise ValueError(wrong)

        ids: set[int] = set()

        def identified(*things: dict) -> None:
            for thing in things:
                need(0 < thing["id"] < 2**62 and thing["id"] not in ids, f"the id {thing['id']} is not above 0, or is there twice")
                ids.add(thing["id"])

        def past(*times: str) -> None:
            for time in times:
                need(
                    re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", time, re.ASCII) is not None and when(time) is not None and time <= self.now,
                    f"{time!r} is not a time (2026-12-21T09:14:05Z) up to the start of the run's date",
                )

        def different(names: list, what: str) -> None:
            need(len({name.casefold() if isinstance(name, str) else name for name in names}) == len(names), f"{what} must be different: {names}")

        # People.
        self.users = {user["login"].lower(): user for user in state["users"]}
        self.orgs = {org["login"].lower(): org for org in state.get("orgs", [])}
        accounts = [*state["users"], *state.get("orgs", [])]
        different([account["login"] for account in accounts], "logins")

        def people(*logins: str) -> None:
            for login in logins:
                need(login.lower() in self.users and self.users[login.lower()]["login"] == login, f"there is no user {login!r}")

        for account in accounts:
            need(LOGIN.fullmatch(account["login"]) is not None, f"{account['login']!r} is not a login")
            identified(account)
        for user in state["users"]:
            past(user["created"])
            need(min(user.get("followers", 0), user.get("following", 0)) >= 0, f"{user['login']} has a count below 0")
            need(not re.search(r"[<>\n\0]", user.get("name", "") + user.get("email", "")), f"{user['login']} has a name or an email that git cannot write")
        people(state["user"])
        for org in state.get("orgs", []):
            people(*org["members"])
            different([team["slug"] for team in org.get("teams", [])], "slugs of teams")
            different([kind["name"] for kind in org.get("issue_types", [])], "names of issue types")
            identified(*org.get("issue_types", []))
            for team in org.get("teams", []):
                different(team["members"], "members of a team")
                need(set(team["members"]) <= set(org["members"]), f"a member of the team {team['slug']} is not one of {org['login']}")

        # Commits.
        made: dict[str, Commit] = getattr(self, "by_id", {})
        self.by_id: dict[str, Commit] = {}
        self.commits: dict[str, Commit] = {}
        for record in state["commits"]:
            name = record["id"]
            need(bool(name) and name not in self.by_id, f"the commit id {name!r} is empty or there twice")
            need(all(parent in self.by_id for parent in record["parents"]), f"a parent of the commit {name} does not come before it")
            different(record["parents"], "parents of a commit")
            for author in (record["author"], record.get("committer")):
                if isinstance(author, dict):
                    need(not re.search(r"[<>\n\0]", author["name"] + author["email"]), f"the commit {name} has an author that git cannot write")
                elif author is not None:
                    people(author)
            past(record["at"], record.get("committed", record["at"]))
            need("\0" not in record["message"] and bool(record["message"].strip()), f"the commit {name} has no message, or one with a NUL")
            old = made.get(name)
            if old is None or old.record != record or old.parents != tuple(self.by_id[parent].sha for parent in record["parents"]):
                old = self.made(record)
            else:
                old = old._replace(record=record)
            need(not SHA.fullmatch(name) or old.sha == name, f"the commit {name} is really {old.sha}")
            need(old.sha not in self.commits, f"the commit {name} is there twice")
            self.by_id[name] = self.commits[old.sha] = old
            different([status["context"] for status in record.get("statuses", [])], "contexts of a commit's statuses")
            past(*(status["at"] for status in record.get("statuses", [])))
            identified(*record.get("check_runs", []))
            for run in record.get("check_runs", []):
                past(*(run[key] for key in ("started", "completed") if key in run))
                need((run["status"] == "completed") == ("conclusion" in run), f"the check run {run['name']} must have a conclusion when completed, and only then")

        # Repositories.
        self.repositories = {self.full(repo).lower(): repo for repo in state["repositories"]}
        different([self.full(repo) for repo in state["repositories"]], "names of repositories")
        self.issues: dict[int, tuple[dict, dict]] = {}
        for repo in state["repositories"]:
            full = self.full(repo)
            identified(repo)
            past(repo["created"])
            need(repo["owner"] in {account["login"] for account in accounts}, f"there is no owner {repo['owner']!r}")
            need(NAME.fullmatch(repo["name"]) is not None, f"{repo['name']!r} is not a repository's name")
            people(*repo.get("collaborators", {}))
            need(repo["owner"] not in repo.get("collaborators", {}), f"the owner of {full} is no collaborator")
            need(repo["owner"].lower() in self.orgs or set(repo.get("collaborators", {}).values()) <= {"write"}, f"{full} is a person's, whose collaborators all have the role write")
            topics = repo.get("topics", [])
            need(len(topics) <= 20 and all(map(TOPIC.fullmatch, topics)), f"{full} has over 20 topics, or one that is not up to 50 of a-z, 0-9 and -: {topics}")
            different(topics, f"topics of {full}")
            branches, tags = repo["branches"], repo.get("tags", {})
            need(not any(map(bad_ref, [*branches, *tags, repo["default_branch"]])) and not clashes(branches) and not clashes(tags), f"{full} has a branch or a tag git does not allow")
            need(set(branches.values()) <= set(self.by_id), f"a branch of {full} is at an unknown commit")
            need(not branches or repo["default_branch"] in branches, f"{full} has no branch {repo['default_branch']}")
            need(set(repo.get("protected", {})) <= set(branches), f"{full} protects a branch it does not have")
            need(all(rule.get("approvals", 0) in range(7) for rule in repo.get("protected", {}).values()), f"{full} asks for approvals that are not 0 to 6")
            need(set(tags.values()) <= set(self.by_id), f"a tag of {full} is at an unknown commit")
            need("fork_of" not in repo or repo["fork_of"].lower() in self.repositories, f"{full} is a fork of an unknown repository")
            need(repo.get("stars", 0) >= 0, f"{full} has a count below 0")
            need(repo.get("forks", 0) >= sum(other.get("fork_of", "").lower() == full.lower() for other in state["repositories"]), f"{full} has fewer forks than there are")
            labels, milestones, issues = (repo.get(key, []) for key in ("labels", "milestones", "issues"))
            identified(*labels, *milestones, *issues)
            different([label["name"] for label in labels], f"labels of {full}")
            need(all(label["name"].strip() and COLOR.fullmatch(label["color"]) for label in labels), f"{full} has a label without a name or a color (d73a4a)")
            different([milestone["number"] for milestone in milestones], f"numbers of the milestones of {full}")
            different([issue["number"] for issue in issues], f"numbers of the issues of {full}")
            need(all(item["number"] > 0 for item in (*milestones, *issues)), f"{full} has a number below 1")
            for milestone in milestones:
                past(milestone["at"], milestone.get("closed_at", milestone["at"]))
                people(milestone["user"])
                need("due" not in milestone or when(milestone["due"]) is not None and milestone["due"].endswith("Z"), f"the milestone {milestone['title']} has a due date that is no time")
            for issue in issues:
                need(issue["at"] >= repo["created"], f"{full}#{issue['number']} is older than its repository")
                self.issues[issue["id"]] = repo, issue
        for repo in state["repositories"]:
            self.network(repo)
        for repo, issue in self.issues.values():
            self.check_issue(repo, issue, need, identified, past, different, people)
        parents = Counter(child for _, issue in self.issues.values() for child in issue.get("sub_issues", []))
        need(all(count == 1 for count in parents.values()), "a sub-issue has two parents, or is there twice")
        self.parents = {child: issue["id"] for _, issue in self.issues.values() for child in issue.get("sub_issues", [])}
        need(all(self.depth(issue) < 8 for issue in self.issues), "sub-issues go in a circle, or below eight levels")

        if self.first is None:
            self.first = max(ids)

    def check_issue(self, repo: dict, issue: dict, need: Callable, identified: Callable, past: Callable, different: Callable, people: Callable) -> None:
        name, pull = f"{self.full(repo)}#{issue['number']}", issue.get("pull")
        need(bool(issue["title"].strip()), f"{name} has no title")
        people(issue["user"], *issue.get("assignees", []))
        past(issue["at"], issue.get("updated", issue["at"]))
        different(issue.get("assignees", []), f"assignees of {name}")
        different(issue.get("labels", []), f"labels of {name}")
        need(set(issue.get("labels", [])) <= {label["name"] for label in repo.get("labels", [])}, f"{name} has a label its repository does not have")
        need("milestone" not in issue or issue["milestone"] in [milestone["number"] for milestone in repo.get("milestones", [])], f"{name} has an unknown milestone")
        need("type" not in issue or issue["type"] in [kind["name"] for kind in self.issue_types(repo)], f"{name} has a type its organization does not have")
        closed = issue.get("state") == "closed"
        need(closed == ("closed_at" in issue) == ("closed_by" in issue), f"{name} must have closed_at and closed_by when it is closed, and only then")
        if closed:
            past(issue["closed_at"])
            people(issue["closed_by"])
            need(issue["closed_at"] >= issue["at"], f"{name} was closed before it was opened")
        need("state_reason" not in issue or pull is None and closed == (issue["state_reason"] != "reopened"), f"{name} has a state_reason that does not go with its state")
        need(("duplicate_of" in issue) == (issue.get("state_reason") == "duplicate"), f"{name} must have duplicate_of when it is a duplicate, and only then")
        need(
            "duplicate_of" not in issue or issue["duplicate_of"] != issue["number"] and any(other["number"] == issue["duplicate_of"] and "pull" not in other for other in repo["issues"]),
            f"{name} is a duplicate of no other issue",
        )

        def reacted(thing: dict) -> None:
            identified(*thing.get("reactions", []))
            people(*(reaction["user"] for reaction in thing.get("reactions", [])))
            different([f"{reaction['user']} {reaction['content']}" for reaction in thing.get("reactions", [])], "reactions of a person")

        def said(comments: list[dict]) -> None:
            identified(*comments)
            for comment in comments:
                people(comment["user"])
                past(comment["at"], comment.get("updated", comment["at"]))
                need(comment["at"] >= issue["at"], f"a comment on {name} is older than it")
                need(bool(comment["body"].strip()), f"a comment on {name} is empty")
                reacted(comment)

        reacted(issue)
        said(issue.get("comments", []))
        for child in issue.get("sub_issues", []):
            need(
                pull is None and child in self.issues and "pull" not in self.issues[child][1] and self.issues[child][0]["owner"] == repo["owner"],
                f"{name} has a sub-issue that is no issue of the same owner",
            )
        need(len(issue.get("sub_issues", [])) <= 100, f"{name} has more than 100 sub-issues")
        if pull is None:
            return

        head_repo = self.repositories.get(pull.get("head_repository", self.full(repo)).lower())
        need(head_repo is not None and self.network(head_repo) == self.network(repo), f"the head of {name} is in no fork")
        need("head_repository" not in pull or head_repo is not repo, f"{name} has a head_repository that is its own")
        ends = [pull.get(key) for key in ("head_commit", "base_commit")]
        need(ends.count(None) == (0 if closed else 2), f"{name} must have head_commit and base_commit when it is closed, and only then")
        need(set(ends) - {None} <= set(self.by_id), f"{name} was at an unknown commit")
        need(
            ("merge_commit" in pull) == ("merged_by" in pull) and ("merged_by" not in pull or closed and not pull.get("draft", False)),
            f"{name} must be closed, and no draft, when it is merged, with merge_commit and merged_by",
        )
        people(*pull.get("reviewers", []), *([pull["merged_by"]] if "merged_by" in pull else []))
        need(pull.get("merge_commit", ends[0]) in (None, *self.by_id), f"{name} was merged as an unknown commit")
        different(pull.get("reviewers", []), f"reviewers of {name}")
        need(issue["user"] not in pull.get("reviewers", []), f"{name} asks its author for a review")
        need(set(pull.get("team_reviewers", [])) <= set(self.teams(repo)), f"{name} asks an unknown team for a review")
        if not closed:
            need(pull["head"] in head_repo["branches"] and pull["base"] in repo["branches"], f"{name} is open, but not between two branches")
            need(
                not any(other is not issue and "pull" in other and other.get("state") != "closed" and self.between(other) == self.between(issue) for other in repo["issues"]),
                f"{name} is not the only open pull request between its branches",
            )
        base, head = self.ends(repo, issue)
        need(self.start(base, head) is not None and head not in self.ancestors(base), f"{name} has no commits of its own")
        reviews, threads, within = pull.get("reviews", []), pull.get("threads", []), self.ancestors(head)
        identified(*reviews, *threads)
        pending = [review["user"] for review in reviews if review["state"] == "PENDING"]
        need(pending in ([], [self.state["user"]]), f"{name} may have a pending review of the account only, and one")
        for review in reviews:
            people(review["user"])
            past(review["at"])
            need(review["commit"] in self.by_id and self.by_id[review["commit"]].sha in within, f"a review of {name} is of a commit its head branch does not have")
            need(review["user"] != issue["user"] or review["state"] in ("COMMENTED", "PENDING"), f"{name} is approved, or not, by its author")
        for thread in threads:
            need(
                bool(thread["comments"]) and {comment["review"] for comment in thread["comments"] if "review" in comment} <= {review["id"] for review in reviews},
                f"a thread of {name} has no comments, or one of an unknown review",
            )
            said(thread["comments"])
            need(thread["commit"] in self.by_id and self.by_id[thread["commit"]].sha in within, f"a thread of {name} is at a commit its head branch does not have")
            need(thread["base"] in self.by_id and self.by_id[thread["base"]].sha in self.ancestors(self.by_id[thread["commit"]].sha), f"a thread of {name} has a base that is not below its commit")
            need(self.shown(thread), f"a thread of {name} is on a line its diff does not show: {thread['path']}, {thread.get('line')}")

    def made(self, record: dict) -> Commit:
        """The commit of a record, its files and SHA."""
        parents = tuple(self.by_id[parent].sha for parent in record["parents"])
        before = self.commits[parents[0]].tree if parents else {}
        tree = dict(before)
        for path, file in record["files"].items():
            if bad_path(path):
                raise ValueError(f"the commit {record['id']} has a path git does not allow: {path!r}")
            if file is None:
                body = tree.pop(path, None)
            elif isinstance(file, str):
                body = file.encode()
            else:
                try:
                    body = base64.b64decode(file["base64"], validate=True)
                except (binascii.Error, ValueError) as error:
                    raise ValueError(f"the commit {record['id']} has a file that is not base64: {path}") from error
            if body == before.get(path) if file is not None else body is None:
                raise ValueError(f"the commit {record['id']} does not change {path}")
            if file is not None:
                tree[path] = body
        if clashes(tree):
            raise ValueError(f"the commit {record['id']} has a file where a folder is")
        inside = folders(tree)
        author, committer = self.signed(record)

        def stamped(who: str, person: dict) -> str:
            return f"{who} {person['name']} <{person['email']}> {int(when(person['date']).timestamp())} +0000\n"

        body = "".join([f"tree {inside['']}\n", *(f"parent {parent}\n" for parent in parents), stamped("author", author), stamped("committer", committer), "\n", record["message"]])
        return Commit(record, hashed("commit", body.encode()), parents, tree, inside)

    def person(self, author: str | dict, at: str) -> dict:
        """Who made something in git, as git writes them."""
        if isinstance(author, str):
            user = self.users[author.lower()]
            author = {"name": user.get("name") or user["login"], "email": user.get("email") or f"{user['id']}+{user['login']}@users.noreply.github.com"}
        return {"name": author["name"], "email": author["email"], "date": at}

    def signed(self, record: dict) -> tuple[dict, dict]:
        """The author and the committer of a commit."""
        return self.person(record["author"], record["at"]), self.person(record.get("committer", record["author"]), record.get("committed", record["at"]))

    # ------------------------------------------------------------------------------------------------
    # The arguments.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The arguments as the connector reads them, checked: numbers may be texts, null and an empty choice are nothing,
        page 0 is the first; the defaults of the schema are there."""
        schema, name = tool["inputSchema"], tool["name"]
        known, given = schema.get("properties", {}), {}
        for key, value in arguments.items():
            about = known.get(key, {})
            if key in known and (value is None and "anyOf" not in about or value == "" and "enum" in about):
                continue
            if about.get("type") in ("number", "integer"):
                value = whole(key, value)
                if value == 0 and key in ("page", "perPage"):
                    continue
            if name == "list_issues" and key in ("state", "orderBy", "direction") and isinstance(value, str):
                value = value.upper()
            if (
                key in ("owner", "repo", "parent_owner", "parent_repo", "organization")
                and isinstance(value, str)
                and (value in (".", "..") or re.search(r"[/\\?#%\s\x00-\x1f\x7f-\x9f]", value))
            ):
                raise ToolError(f"invalid {key}: repository path segments cannot be '.' or '..' and must not contain URL delimiters, whitespace, or control characters")
            # The texts whose schemas ask for a character.
            if value == "" and (key == "type" and name == "issue_write" or key == "body" and name == "add_issue_comment"):
                raise ToolError("parameter type must not be empty" if key == "type" else "body cannot be empty when provided")
            given[key] = value
        for key in schema.get("required", []):
            if key not in given or given[key] in ("", 0):
                raise ToolError(f"missing required parameter: {key}")

        found = problem(schema | {"additionalProperties": False}, given, "arguments", {})
        if found:
            raise ToolError(f"Invalid arguments for tool {name}: {found}")
        return {key: value["default"] for key, value in known.items() if "default" in value} | given

    @staticmethod
    def paged(items: list, a: dict) -> list:
        page, size = a.get("page", 1), a.get("perPage", 30)
        return items[(page - 1) * size:page * size]

    @staticmethod
    def cursored(items: list, a: dict, key: Callable, size: int, fail: Failure) -> tuple[list, dict]:
        """A page of ``items`` after the one that ``after`` names, and its pageInfo."""

        def cursor(item) -> str:
            return base64.b64encode(f"cursor:v2:{key(item)}".encode()).decode()

        start = 0
        if after := a.get("after"):
            start = next((place for place, item in enumerate(items, 1) if cursor(item) == after), 0)
            if not start:
                raise fail(400, f"`{after}` does not appear to be a valid cursor.")
        page = items[start:start + size]
        info = {"hasNextPage": start + size < len(items), "hasPreviousPage": start > 0}
        return page, info | ({"startCursor": cursor(page[0]), "endCursor": cursor(page[-1])} if page else {})

    # ------------------------------------------------------------------------------------------------
    # People, repositories and who may do what.

    @staticmethod
    def full(repo: dict) -> str:
        return f"{repo['owner']}/{repo['name']}"

    @staticmethod
    def node(prefix: str, thing: dict) -> str:
        return f"{prefix}_kwDO{base64.urlsafe_b64encode(thing['id'].to_bytes(8)).decode().rstrip('=')}"

    def new_id(self) -> int:
        return self.first + self.new_number()

    def role(self, repo: dict, login: str | None = None) -> int:
        """What someone, or the account, may do in a repository, from READ to ADMIN; 0 when they cannot see it."""
        login = login or self.state["user"]
        member = self.orgs.get(repo["owner"].lower(), {}).get("members", {}).get(login)
        if repo["owner"] == login or member == "admin":
            return ADMIN
        given = repo.get("collaborators", {}).get(login)
        return ROLES.index(given) + 1 if given else READ if member or not repo["private"] else 0

    def belongs(self, repo: dict, login: str) -> bool:
        """Whether someone has a role in a repository of their own, not as anyone has in a public one."""
        return repo["owner"] == login or login in repo.get("collaborators", {}) or login in self.orgs.get(repo["owner"].lower(), {}).get("members", {})

    def association(self, repo: dict, login: str) -> str:
        if repo["owner"] == login:
            return "OWNER"
        if login in self.orgs.get(repo["owner"].lower(), {}).get("members", {}):
            return "MEMBER"
        if login in repo.get("collaborators", {}):
            return "COLLABORATOR"
        tip = repo["branches"].get(repo["default_branch"])
        return "CONTRIBUTOR" if tip and any(self.commits[sha].record["author"] == login for sha in self.ancestors(self.by_id[tip].sha)) else "NONE"

    def repository(self, a: dict, fail: Failure, need: int = READ, changes: bool = False) -> dict:
        """The repository a call names, when the account has the role ``need`` in it, and may change it if it ``changes``."""
        repo = self.repositories.get(f"{a['owner']}/{a['repo']}".lower())
        if repo is None or not self.role(repo):
            raise fail.missing(f"a Repository with the name '{a['owner']}/{a['repo']}'")
        if (need > READ or changes) and repo.get("archived", False):
            raise fail(403, "Repository was archived so is read-only.")
        if self.role(repo) < need:
            raise fail(403, f"You need the {ROLES[need - 1]} role in {self.full(repo)}, or a higher one, for this.")
        return repo

    def network(self, repo: dict) -> str:
        """The repository at the root of a fork's network, a ValueError when there is none."""
        seen = [self.full(repo).lower()]
        while above := self.repositories[seen[-1]].get("fork_of", "").lower():
            if above in seen:
                raise ValueError(f"{self.full(repo)} is a fork of itself")
            seen.append(above)
        return seen[-1]

    def teams(self, repo: dict) -> dict[str, list[str]]:
        """Who is in the teams of a repository's organization, by their slugs."""
        return {team["slug"]: team["members"] for team in self.orgs.get(repo["owner"].lower(), {}).get("teams", [])}

    def issue_types(self, repo: dict) -> list[dict]:
        return self.orgs.get(repo["owner"].lower(), {}).get("issue_types", [])

    def small_user(self, login: str) -> dict:
        account = self.users.get(login.lower()) or self.orgs[login.lower()]
        return {"login": account["login"], "id": account["id"], "profile_url": SITE + account["login"], "avatar_url": f"https://avatars.githubusercontent.com/u/{account['id']}?v=4"}

    def whole_user(self, login: str) -> dict:
        small, url, one = self.small_user(login), f"{API}users/{login}", login.lower() in self.users
        return {
            "login": small["login"],
            "id": small["id"],
            "user_view_type": "public",
            "node_id": self.node("U" if one else "O", small),
            "avatar_url": small["avatar_url"],
            "html_url": small["profile_url"],
            "gravatar_id": "",
            "type": "Organization" if not one else "Bot" if login.endswith("[bot]") else "User",
            "site_admin": False,
            "url": url,
            "events_url": url + "/events{/privacy}",
            "following_url": url + "/following{/other_user}",
            "followers_url": url + "/followers",
            "gists_url": url + "/gists{/gist_id}",
            "organizations_url": url + "/orgs",
            "received_events_url": url + "/received_events",
            "repos_url": url + "/repos",
            "starred_url": url + "/starred{/owner}{/repo}",
            "subscriptions_url": url + "/subscriptions",
        }

    def repository_facts(self, repo: dict) -> dict:
        """What follows from the rest of a repository: its language, when it last changed and its open issues."""
        tree, sizes = self.commits[self.tip(repo)].tree if repo["branches"] else {}, Counter()
        for path, body in tree.items():
            if (language := LANGUAGES.get(path.rpartition(".")[2].lower())) and "." in path:
                sizes[language] += len(body)
        return {
            "language": min(sizes, key=lambda name: (-sizes[name], name), default=None),
            "pushed": max([self.signed(self.by_id[tip].record)[1]["date"] for tip in repo["branches"].values()], default=repo["created"]),
            "open": sum(issue.get("state") != "closed" for issue in repo.get("issues", [])),
        }

    def small_repository(self, repo: dict) -> dict:
        facts = self.repository_facts(repo)
        return kept(
            "id name full_name html_url stargazers_count forks_count open_issues_count private fork archived",
            id=repo["id"],
            name=repo["name"],
            full_name=self.full(repo),
            description=repo.get("description"),
            html_url=SITE + self.full(repo),
            language=facts["language"],
            stargazers_count=repo.get("stars", 0),
            forks_count=repo.get("forks", 0),
            open_issues_count=facts["open"],
            updated_at=max(facts["pushed"], repo["created"]),
            created_at=repo["created"],
            topics=repo.get("topics"),
            private=repo["private"],
            fork="fork_of" in repo,
            archived=repo.get("archived", False),
            default_branch=repo["default_branch"],
        )

    # ------------------------------------------------------------------------------------------------
    # Commits, branches and files.

    def tip(self, repo: dict, branch: str | None = None) -> str:
        return self.by_id[repo["branches"][branch or repo["default_branch"]]].sha

    def ancestors(self, *shas: str) -> set[str]:
        """The commits reached from some, themselves among them."""
        found, ahead = set(), [*shas]
        while ahead:
            if (sha := ahead.pop()) not in found:
                found.add(sha)
                ahead += self.commits[sha].parents
        return found

    def history(self, sha: str, without: set[str] = frozenset()) -> list[str]:
        """The commits reached from one, newest first, as git log lists them."""
        order = {sha: place for place, sha in enumerate(self.commits)}

        def key(sha: str) -> tuple[float, int, str]:
            return -when(self.signed(self.commits[sha].record)[1]["date"]).timestamp(), -order[sha], sha

        found, seen, ahead = [], {sha}, [] if sha in without else [key(sha)]
        while ahead:
            *_, sha = heapq.heappop(ahead)
            found.append(sha)
            for parent in self.commits[sha].parents:
                if parent not in seen and parent not in without:
                    seen.add(parent)
                    heapq.heappush(ahead, key(parent))
        return found

    def start(self, base: str, head: str) -> str | None:
        """The best common ancestor of two commits, the newest when there are several."""
        common = self.ancestors(base) & self.ancestors(head)
        best = common - self.ancestors(*(parent for sha in common for parent in self.commits[sha].parents))
        return max(best, key=list(self.commits).index, default=None)

    def reached(self, repo: dict) -> set[str]:
        """The commits a repository shows: those of its branches, tags and pull requests."""
        pulls = [self.ends(repo, issue)[1] for issue in repo.get("issues", []) if "pull" in issue]
        merges = [self.by_id[issue["pull"]["merge_commit"]].sha for issue in repo.get("issues", []) if "merge_commit" in issue.get("pull", {})]
        return self.ancestors(*(self.tip(repo, branch) for branch in repo["branches"]), *(self.by_id[tag].sha for tag in repo.get("tags", {}).values()), *pulls, *merges)

    def resolved(self, repo: dict, name: str) -> str | None:
        """The commit a branch, a tag, a reference or a (short) SHA names."""
        short = name.removeprefix("refs/")
        if name == "HEAD":
            return self.tip(repo) if repo["branches"] else None
        for kind, known in (("heads/", repo["branches"]), ("tags/", repo.get("tags", {}))):
            for given in (short.removeprefix(kind) if short.startswith(kind) else None, name):
                if given in known:
                    return self.by_id[known[given]].sha
        if (pull := re.fullmatch(r"refs/pull/(\d{1,9})/head", name, re.ASCII)) and (issue := self.issue_of(repo, int(pull[1]))) and "pull" in issue:
            return self.ends(repo, issue)[1]
        if re.fullmatch(r"[0-9a-fA-F]{7,40}", name, re.ASCII):
            found = [sha for sha in self.reached(repo) if sha.startswith(name.lower())]
            return found[0] if len(found) == 1 else None
        return None

    def login_of(self, author: str | dict) -> str | None:
        """The account a commit's author is, by its login or its email."""
        if isinstance(author, str):
            return author
        return next((user["login"] for user in self.state["users"] if user.get("email", "").lower() == author["email"].lower() != ""), None)

    def small_commit(self, repo: dict, sha: str, told: str = "none", files: list[Change] = ()) -> dict:
        """MinimalCommit, with the counts and ``files`` when more is ``told``."""
        commit = self.commits[sha]
        author, committer = self.signed(commit.record)
        logins = [self.login_of(commit.record["author"]), self.login_of(commit.record.get("committer", commit.record["author"]))]
        found = {"sha": sha, "html_url": f"{SITE}{self.full(repo)}/commit/{sha}", "commit": {"message": content(commit.record["message"]), "author": author, "committer": committer}}
        found |= {who: self.small_user(login) for who, login in zip(("author", "committer"), logins, strict=True) if login}
        if told != "none":
            every = self.changed(sha)
            added, deleted = (sum(patch(change.old, change.new)[place] for change in every) for place in (0, 1))
            found["stats"] = kept("", additions=added, deletions=deleted, total=added + deleted)
            if files:
                found["files"] = [self.small_file(change, told == "full_patch") for change in files]
        return found

    @staticmethod
    def small_file(change: Change, patched: bool, renamed: bool = False) -> dict:
        added, deleted, diff = patch(change.old, change.new)
        return kept(
            "filename",
            filename=change.path,
            status=change.status,
            additions=added,
            deletions=deleted,
            changes=added + deleted,
            patch=diff if patched else None,
            previous_filename=change.previous if renamed else None,
        )

    def changed(self, sha: str) -> list[Change]:
        """What a commit changes from its first parent."""
        commit = self.commits[sha]
        return changes(self.commits[commit.parents[0]].tree if commit.parents else {}, commit.tree)

    def git_commit(self, repo: dict, sha: str) -> dict:
        """A commit as GitHub's Git database gives it."""
        commit, url = self.commits[sha], f"{API}repos/{self.full(repo)}/git/commits/"
        author, committer = ({key: person[key] for key in ("date", "name", "email")} for person in self.signed(commit.record))
        page = f"{SITE}{self.full(repo)}/commit/"
        return {
            "sha": sha,
            "author": author,
            "committer": committer,
            "message": commit.record["message"],
            "tree": {"sha": commit.folders[""]},
            "parents": [{"sha": parent, "html_url": page + parent, "url": url + parent} for parent in commit.parents],
            "html_url": page + sha,
            "url": url + sha,
            "verification": {"verified": False, "reason": "unsigned"},
            "node_id": f"C_kwDO{base64.urlsafe_b64encode(bytes.fromhex(sha)).decode().rstrip('=')}",
        }

    def reference(self, repo: dict, ref: str, sha: str) -> dict:
        url = f"{API}repos/{self.full(repo)}/git/"
        named = base64.urlsafe_b64encode(f"{repo['id']}:{ref}".encode()).decode().rstrip("=")
        return {"ref": ref, "url": url + ref, "object": {"type": "commit", "sha": sha, "url": f"{url}commits/{sha}"}, "node_id": f"REF_{named}"}

    def commit(self, tree: dict[str, bytes], parents: list[str], message: str, **other) -> str:
        """A new commit, now and by the account if not ``other`` is said. The same commit again is the one there is."""
        before = self.commits[parents[0]].tree if parents else {}
        files = {path: None for path in before if path not in tree}
        files |= {path: body.decode() if text_of(body) is not None else {"base64": base64.b64encode(body).decode()} for path, body in tree.items() if before.get(path) != body}
        record = {"id": "", "parents": [self.commits[parent].record["id"] for parent in parents], "author": self.state["user"], "at": self.now, "message": message, "files": files} | other
        made = self.made(record)
        if made.sha not in self.commits:
            record["id"] = made.sha
            self.state["commits"].append(record)
            self.by_id[made.sha] = self.commits[made.sha] = made
        return made.sha

    def move(self, repo: dict, branch: str, sha: str, merges: dict | None = None) -> None:
        """Puts a branch at a commit, with what follows: the pull request this ``merges``, and any other open one into the
        branch whose commits are now all in it, is merged; on the default branch, what they and the new commits say they
        close is closed."""
        base, before = repo["branches"].get(branch), self.ancestors(self.tip(repo, branch)) if branch in repo["branches"] else set()
        repo["branches"][branch], now = self.commits[sha].record["id"], self.ancestors(sha)
        done = [
            issue
            for issue in repo.get("issues", [])
            if "pull" in issue and issue.get("state") != "closed" and issue["pull"]["base"] == branch and (issue is merges or self.ends(repo, issue)[1] in now)
        ]
        for issue in done:
            self.close(repo, issue)
            issue["pull"].pop("draft", None)
            issue["pull"] |= {"base_commit": base, "merge_commit": self.commits[sha].record["id"], "merged_by": self.state["user"]}
        if branch == repo["default_branch"]:
            for text in (*(issue["body"] for issue in done), *(self.commits[new].record["message"] for new in self.history(sha, before))):
                for where, issue in self.named(repo, text):
                    able = self.role(where) >= (READ if issue["user"] == self.state["user"] else TRIAGE)
                    if able and issue.get("state") != "closed" and not where.get("archived", False):
                        self.close(where, issue)

    def close(self, repo: dict, issue: dict) -> None:
        """Closes an issue, as completed, or a pull request, where its branches are."""
        if "pull" in issue:
            base, head = self.ends(repo, issue)
            issue["pull"] |= {"head_commit": self.commits[head].record["id"], "base_commit": self.commits[base].record["id"]}
        else:
            issue["state_reason"] = "completed"
        issue |= {"state": "closed", "closed_at": self.now, "closed_by": self.state["user"], "updated": self.now}

    def named(self, repo: dict, text: str) -> list[tuple[dict, dict]]:
        """The issues and pull requests a text says it closes."""
        found = []
        for given, address, place in CLOSES.findall(text):
            where = self.repositories.get((given or address or self.full(repo)).lower())
            issue = self.issue_of(where, int(place)) if where else None
            if issue and (where, issue) not in found:
                found.append((where, issue))
        return found

    def links(self, repo: dict, issue: dict) -> list[tuple[dict, dict]]:
        """The issues a pull request is linked to: those its description names, when it goes into the default branch."""
        into = "pull" in issue and issue["pull"]["base"] == repo["default_branch"]
        return [(where, other) for where, other in self.named(repo, issue["body"]) if "pull" not in other] if into else []

    def protection(self, repo: dict, branch: str) -> str | None:
        """Why the account cannot push to a branch, None when it can."""
        rule = repo.get("protected", {}).get(branch, {})
        if self.role(repo) == ADMIN and not rule.get("enforce_admins", False):
            return None
        if rule.get("approvals"):
            return "Changes must be made through a pull request."
        return f"Required status check {quoted(rule['checks'][0])} is expected." if rule.get("checks") else None

    # ------------------------------------------------------------------------------------------------
    # Issues and pull requests.

    @staticmethod
    def issue_of(repo: dict, wanted: int) -> dict | None:
        return next((issue for issue in repo.get("issues", []) if issue["number"] == wanted), None)

    def issue(self, repo: dict, wanted: int, fail: Failure, kind: str = "") -> dict:
        """The issue or pull request with a number: only the one or the other when ``kind`` says so."""
        issue = self.issue_of(repo, wanted)
        if issue is None or kind and kind != ("PullRequest" if "pull" in issue else "Issue"):
            raise fail.missing(f"a{'n' if kind == 'Issue' else ''} {kind} with the number of {wanted}")
        return issue

    def depth(self, issue: int) -> int:
        """How many issues are above one, 8 when they go in a circle."""
        above = 0
        while issue in self.parents and above < 8:
            issue, above = self.parents[issue], above + 1
        return above

    @staticmethod
    def between(issue: dict) -> tuple:
        pull = issue["pull"]
        return pull.get("head_repository", "").lower(), pull["head"], pull["base"]

    def head_repository(self, repo: dict, issue: dict) -> dict:
        return self.repositories[issue["pull"].get("head_repository", self.full(repo)).lower()]

    def ends(self, repo: dict, issue: dict) -> tuple[str, str]:
        """The commits of a pull request's base and head: its branches', or those it was closed at."""
        pull = issue["pull"]
        if issue.get("state") == "closed":
            return self.by_id[pull["base_commit"]].sha, self.by_id[pull["head_commit"]].sha
        return self.tip(repo, pull["base"]), self.tip(self.head_repository(repo, issue), pull["head"])

    def pull_changes(self, repo: dict, issue: dict) -> list[Change]:
        """The diff of a pull request."""
        base, head = self.ends(repo, issue)
        return changes(self.commits[self.start(base, head)].tree, self.commits[head].tree)

    def pull_commits(self, repo: dict, issue: dict) -> list[str]:
        """The commits of a pull request, the first one first."""
        base, head = self.ends(repo, issue)
        return self.history(head, self.ancestors(base))[::-1]

    def shown(self, thread: dict) -> bool:
        """Whether the diff a thread was started in shows the lines it is on."""
        change = next((change for change in changes(self.by_id[thread["base"]].tree, self.by_id[thread["commit"]].tree) if change.path == thread["path"]), None)
        if change is None:
            return False
        if "line" not in thread:
            return not {"side", "start_line", "start_side"} & set(thread)
        side = thread.get("side", "RIGHT")
        first, first_side = thread.get("start_line"), thread.get("start_side", side)
        if "start_side" in thread and first is None or first is not None and first_side == side and first >= thread["line"]:
            return False
        for low, high, left, right, _ in hunks(change.old, change.new) if None not in map(text_of, (change.old, change.new)) else ():
            seen = {"LEFT": range(low + 1, high + 1), "RIGHT": range(left + 1, right + 1)}
            if thread["line"] in seen[side] and (first is None or first in seen[first_side]):
                return True
        return False

    def line_now(self, repo: dict, issue: dict, thread: dict, key: str) -> int | None:
        """Where a line of a thread is now, None once it changed."""
        then, (base, now) = "commit", self.ends(repo, issue)
        if thread.get("start_side" if key == "start_line" and "start_side" in thread else "side", "RIGHT") == "LEFT":
            then, now = "base", self.start(base, now)
        old, new = self.by_id[thread[then]].tree.get(thread["path"]), self.commits[now].tree.get(thread["path"])
        if None in (old, new):
            return None
        moved = 0
        for low, high, left, right in differences(old, new):
            if low < thread[key] <= high:
                return None
            if high < thread[key]:
                moved = right - high
        return thread[key] + moved

    def updated(self, issue: dict) -> str:
        """When an issue last changed."""
        pull = issue.get("pull", {})
        said = [*issue.get("comments", []), *(comment for thread in pull.get("threads", []) for comment in thread["comments"])]
        reviewed = [review["at"] for review in pull.get("reviews", []) if review["state"] != "PENDING"]
        return max(issue["at"], issue.get("updated", ""), issue.get("closed_at", ""), *reviewed, *(comment.get("updated", comment["at"]) for comment in said))

    @staticmethod
    def reactions(thing: dict) -> dict:
        counts = Counter(reaction["content"] for reaction in thing.get("reactions", []))
        return {"total_count": counts.total()} | {emoji: counts[emoji] for emoji in EMOJI}

    def react(self, thing: dict, emoji: str) -> int:
        """The id of the account's reaction, made if it is not there."""
        mine = {"user": self.state["user"], "content": emoji}
        found = next((reaction for reaction in thing.get("reactions", []) if mine.items() <= reaction.items()), None)
        if found is None:
            thing.setdefault("reactions", []).append(found := {"id": self.new_id()} | mine)
        return found["id"]

    def address(self, repo: dict, issue: dict) -> str:
        return f"{SITE}{self.full(repo)}/{'pull' if 'pull' in issue else 'issues'}/{issue['number']}"

    def small_comment(self, repo: dict, issue: dict, comment: dict) -> dict:
        return kept(
            "id html_url reactions", id=comment["id"], body=content(comment["body"]), html_url=f"{self.address(repo, issue)}#issuecomment-{comment['id']}", user=self.small_user(comment["user"]),
            author_association=self.association(repo, comment["user"]), reactions=self.reactions(comment), created_at=comment["at"], updated_at=comment.get("updated", comment["at"]),
        )

    def small_issue(self, repo: dict, issue: dict) -> dict:
        milestone = next((milestone["title"] for milestone in repo.get("milestones", []) if milestone["number"] == issue.get("milestone")), None)
        return kept(
            "number title state assignees reactions",
            number=issue["number"],
            title=plain(issue["title"]),
            body=content(issue["body"]),
            state=issue.get("state", "open"),
            state_reason=issue.get("state_reason"),
            draft=issue.get("pull", {}).get("draft"),
            locked=issue.get("locked"),
            html_url=self.address(repo, issue),
            user=self.small_user(issue["user"]),
            author_association=self.association(repo, issue["user"]),
            labels=issue.get("labels"),
            assignees=issue.get("assignees", []),
            milestone=milestone,
            comments=len(issue.get("comments", [])),
            reactions=self.reactions(issue),
            created_at=issue["at"],
            updated_at=self.updated(issue),
            closed_at=issue.get("closed_at"),
            closed_by=issue.get("closed_by"),
            issue_type=issue.get("type"),
        )

    def listed_issue(self, issue: dict) -> dict:
        """An issue as list_issues has it, from GraphQL."""
        return kept(
            "number title state assignees",
            number=issue["number"],
            title=plain(issue["title"]),
            body=content(issue["body"]),
            state=issue.get("state", "open").upper(),
            user={"login": issue["user"]},
            labels=issue.get("labels"),
            assignees=issue.get("assignees", []),
            comments=len(issue.get("comments", [])),
            created_at=issue["at"],
            updated_at=self.updated(issue),
        )

    def issue_reference(self, repo: dict, issue: dict) -> dict:
        state = "MERGED" if "merged_by" in issue.get("pull", {}) else issue.get("state", "open").upper()
        return {"number": issue["number"], "title": plain(issue["title"]), "state": state, "url": self.address(repo, issue), "repository": self.full(repo)}

    def label_of(self, repo: dict, name: str) -> dict | None:
        return next((label for label in repo.get("labels", []) if label["name"].casefold() == name.casefold()), None)

    def summary(self, issue: dict) -> dict:
        """The sub-issues of an issue, counted."""
        children = [self.issues[child][1] for child in issue.get("sub_issues", [])]
        done = sum(child.get("state") == "closed" for child in children)
        return {"total": len(children), "completed": done, "percent_completed": 100 * done // len(children) if children else 0}

    def whole_issue(self, repo: dict, issue: dict) -> dict:
        """An issue as GitHub's REST gives it, its title and body as the connector does."""
        url, pull = f"{API}repos/{self.full(repo)}", issue.get("pull")
        own, page = f"{url}/issues/{issue['number']}", self.address(repo, issue)
        labels = [
            {
                "id": label["id"],
                "url": f"{url}/labels/{label['name']}",
                "name": label["name"],
                "color": label["color"],
                "description": label.get("description"),
                "default": label["name"] in [name for name, *_ in LABELS],
                "node_id": self.node("LA", label),
            }
            for label in map(functools.partial(self.label_of, repo), issue.get("labels", []))
        ]
        assignees = [self.whole_user(login) for login in issue.get("assignees", [])]
        kind = next((kind for kind in self.issue_types(repo) if kind["name"] == issue.get("type")), None)
        found = {
            "id": issue["id"],
            "number": issue["number"],
            "state": issue.get("state", "open"),
            "state_reason": issue.get("state_reason"),
            "locked": issue.get("locked", False),
            "title": plain(issue["title"]),
            "body": content(issue["body"]) or None,
            "author_association": self.association(repo, issue["user"]),
            "user": self.whole_user(issue["user"]),
            "labels": labels or None,
            "assignee": assignees[0] if assignees else None,
            "comments": len(issue.get("comments", [])),
            "closed_at": issue.get("closed_at"),
            "created_at": issue["at"],
            "updated_at": self.updated(issue),
            "url": own,
            "html_url": page,
            "comments_url": own + "/comments",
            "events_url": own + "/events",
            "labels_url": own + "/labels{/name}",
            "repository_url": url,
            "milestone": self.whole_milestone(repo, issue["milestone"]) if "milestone" in issue else None,
            "pull_request": None
            if pull is None
            else kept("", url=f"{url}/pulls/{issue['number']}", html_url=page, diff_url=page + ".diff", patch_url=page + ".patch", merged_at=issue["closed_at"] if "merged_by" in pull else None),
            "reactions": self.reactions(issue) | {"url": own + "/reactions"},
            "assignees": assignees or None,
            "node_id": self.node("I" if pull is None else "PR", issue),
            "draft": None if pull is None else pull.get("draft", False),
            "type": kind and self.whole_type(kind),
            "sub_issues_summary": self.summary(issue) if pull is None else None,
        }
        return {key: value for key, value in found.items() if value is not None}

    def whole_type(self, kind: dict) -> dict:
        return {
            key: value
            for key, value in {"id": kind["id"], "node_id": self.node("IT", kind), "name": kind["name"], "description": kind.get("description"), "color": kind.get("color"), "is_enabled": True}.items()
            if value is not None
        }

    def whole_milestone(self, repo: dict, wanted: int) -> dict:
        [milestone] = [milestone for milestone in repo["milestones"] if milestone["number"] == wanted]
        url, states = f"{API}repos/{self.full(repo)}/milestones/{wanted}", Counter(issue.get("state", "open") for issue in repo.get("issues", []) if issue.get("milestone") == wanted)
        found = {
            "url": url,
            "html_url": f"{SITE}{self.full(repo)}/milestone/{wanted}",
            "labels_url": url + "/labels",
            "id": milestone["id"],
            "number": wanted,
            "state": "closed" if "closed_at" in milestone else "open",
            "title": milestone["title"],
            "description": milestone.get("description"),
            "creator": self.whole_user(milestone["user"]),
            "open_issues": states["open"],
            "closed_issues": states["closed"],
            "created_at": milestone["at"],
            "updated_at": milestone.get("closed_at", milestone["at"]),
            "closed_at": milestone.get("closed_at"),
            "due_on": milestone.get("due"),
            "node_id": self.node("MI", milestone),
        }
        return {key: value for key, value in found.items() if value is not None}

    def small_pull(self, repo: dict, issue: dict, alone: bool) -> dict:
        """MinimalPullRequest. Only the pull request ``alone`` has its counts, who merged it and whether it can be merged."""
        pull, (base, head), told = issue["pull"], self.ends(repo, issue), self.small_issue(repo, issue)
        diffs = [patch(change.old, change.new) for change in self.pull_changes(repo, issue)] if alone else []

        def end(branch: str, sha: str, where: dict) -> dict:
            return {"ref": branch, "sha": sha, "repo": kept("full_name", full_name=self.full(where), description=where.get("description"))}

        return kept(
            "number title state draft merged html_url",
            number=issue["number"],
            title=told["title"],
            body=told.get("body"),
            state=told["state"],
            draft=pull.get("draft", False),
            merged="merged_by" in pull,
            mergeable_state=self.mergeable(repo, issue)[0] if alone else None,
            html_url=told["html_url"],
            user=told["user"],
            labels=told.get("labels"),
            assignees=told["assignees"],
            requested_reviewers=pull.get("reviewers"),
            merged_by=pull.get("merged_by") if alone else None,
            head=end(pull["head"], head, self.head_repository(repo, issue)),
            base=end(pull["base"], base, repo),
            additions=sum(diff[0] for diff in diffs),
            deletions=sum(diff[1] for diff in diffs),
            changed_files=len(diffs),
            commits=len(self.pull_commits(repo, issue)) if alone else 0,
            comments=told.get("comments") if alone else 0,
            created_at=told["created_at"],
            updated_at=told["updated_at"],
            closed_at=told.get("closed_at"),
            merged_at=issue["closed_at"] if "merged_by" in pull else None,
            milestone=told.get("milestone"),
        )

    def checks(self, sha: str) -> dict[str, str]:
        """The statuses and check runs of a commit by name: success, pending or failure."""
        record = self.commits[sha].record
        found = {status["context"]: status["state"].replace("error", "failure") for status in record.get("statuses", [])}
        return found | {run["name"]: "pending" if "conclusion" not in run else "success" if run["conclusion"] in PASSED else "failure" for run in record.get("check_runs", [])}

    @staticmethod
    def verdicts(issue: dict) -> dict[str, str]:
        """What each reviewer last said of a pull request, comments aside."""
        reviews = sorted(issue.get("pull", {}).get("reviews", []), key=lambda review: (review["at"], review["id"]))
        return {review["user"]: review["state"] for review in reviews if review["state"] not in ("COMMENTED", "PENDING")}

    def mergeable(self, repo: dict, issue: dict) -> tuple[str, str]:
        """The mergeable_state of a pull request, and why it cannot be merged, or ""."""
        pull = issue["pull"]
        if issue.get("state") == "closed":
            return "unknown", "Pull Request is not mergeable"
        if pull.get("draft"):
            return "draft", "Pull Request is still a draft"
        base, head = self.ends(repo, issue)
        if merged(*(self.commits[sha].tree for sha in (self.start(base, head), base, head))) is None:
            return "dirty", "Pull Request is not mergeable"
        rule, checks = repo.get("protected", {}).get(pull["base"], {}), self.checks(head)
        verdicts = [state for login, state in self.verdicts(issue).items() if self.role(repo, login) >= WRITE]
        if wanted := rule.get("approvals", 0):
            if "CHANGES_REQUESTED" in verdicts:
                return "blocked", "Changes have been requested by a reviewer with write access."
            if verdicts.count("APPROVED") < wanted:
                return "blocked", f"At least {wanted} approving review{'s are' if wanted > 1 else ' is'} required by reviewers with write access."
        for check in rule.get("checks", []):
            if checks.get(check) != "success":
                return "blocked", f"Required status check {quoted(check)} is {'failing' if checks.get(check) == 'failure' else 'expected'}."
        return "unstable" if set(checks.values()) - {"success"} else "clean", ""

    def writes(self, fail: Failure, resource: str, title: str | None, body: str | None) -> None:
        """Refuses a title or a body GitHub does not take."""
        if title is not None and not title.strip():
            raise fail.invalid(f"{resource}.title", "missing_field")
        for name, text, most in (("title", title, 256), ("body", body, 65536)):
            if text is not None and len(text) > most:
                raise fail.invalid(f"{resource}.{name}", "custom", f"{name} is too long (maximum is {most} characters)")

    # ------------------------------------------------------------------------------------------------
    # The tools: the account and people.

    def get_me(self, a: dict) -> str:
        user = self.users[self.state["user"].lower()]
        owned = Counter(repo["private"] for repo in self.state["repositories"] if repo["owner"] == user["login"])
        private = sum(repo["private"] and self.belongs(repo, user["login"]) for repo in self.state["repositories"])
        details = kept(
            "public_repos public_gists followers following created_at updated_at",
            name=user.get("name"),
            company=user.get("company"),
            blog=user.get("blog"),
            location=user.get("location"),
            email=user.get("email"),
            bio=user.get("bio"),
            twitter_username=user.get("twitter"),
            public_repos=owned[False],
            public_gists=0,
            followers=user.get("followers", 0),
            following=user.get("following", 0),
            created_at=user["created"],
            updated_at=user["created"],
            total_private_repos=private,
            owned_private_repos=owned[True],
        )
        return dumped(self.small_user(user["login"]) | {"details": details})

    # ------------------------------------------------------------------------------------------------
    # The tools: searches.

    def searched(
        self, items: list, a: dict, query: str, fail: Failure, terms: dict, fields: dict, orders: dict, best: Callable, short: bool = False, default: tuple = (), meant: bool = False,
        also: Callable | None = None,
    ) -> tuple[list, dict]:
        """The page of ``items`` a query finds and their count. ``terms`` makes a qualifier's test from its value, ``fields``
        reads the texts that in: names, ``orders`` and ``best`` give what to sort by, the most first. By meaning when ``meant``.
        ``also(item, words)`` finds what no field has."""
        wanted: list[tuple[str, ...]] = []
        tokens = [*TOKEN.finditer(query)]
        texts = [found[0] for found in tokens if not (found[2] and found[3][0] not in ":/")]
        if len("".join(texts)) > 256:
            raise fail.invalid("Search.q", message="The search is longer than 256 characters.")
        if sum(text in ("AND", "OR", "NOT") for text in texts) > 5:
            raise fail.invalid("Search.q", message="More than five AND / OR / NOT operators were used.")
        within = [part for found in tokens if (found[2] or "").lower() == "in" for part in found[3].lower().split(",")]
        if set(within) - set(fields):
            raise fail.invalid("Search.q", message=f"in: takes {', '.join(fields)} here.")
        read = [fields[name] for name in within or default or fields]
        order = {"sort": a.get("sort"), "order": a.get("order")}
        if order["sort"] and order["sort"] not in orders:
            raise fail.invalid("Search.sort", message=f"results are not sorted by {order['sort']} here")

        def term(name: str, value: str) -> Callable:
            value = value.replace('"', "") if "," not in value else value
            if name == "in":
                return lambda item: True
            if name == "sort":
                order["sort"], _, order["order"] = value.removesuffix("-asc").removesuffix("-desc"), None, "asc" if value.endswith("-asc") else "desc"
                if order["sort"] not in orders:
                    raise ValueError(f"sort:{value}")
                return lambda item: True
            if name not in terms:
                raise KeyError(name)
            return terms[name](value)

        def text(said: tuple[str, ...], negated: bool) -> Callable:
            if meant and not negated:
                wanted.append(said)
                return lambda item: True
            return lambda item: any(holds(field(item), said, short) for field in read) or also is not None and also(item, said)

        try:
            test = parsed(query, term, text)
        except KeyError as error:
            raise fail.invalid("Search.q", message=f"the qualifier {error.args[0]}: is not known here.") from error
        except ValueError as error:
            raise fail.invalid("Search.q", message=f"the query cannot be read: {error}.") from error
        found = [item for item in items if test(item)]
        found.sort(key=best, reverse=True)
        if meant and wanted:
            every = {word for said in wanted for word in said}
            every = every - SMALL or every

            def closeness(item) -> tuple[int, int]:
                said = [set(words(field(item))) for field in read]
                return len(every & set().union(*said)), len(every & said[0])

            near = {id(item): closeness(item) for item in found}
            found = sorted((item for item in found if near[id(item)][0]), key=lambda item: near[id(item)], reverse=True)
        if order["sort"] in orders:
            found.sort(key=orders[order["sort"]], reverse=order["order"] != "asc")
        if (a.get("page", 1) - 1) * a.get("perPage", 30) >= 1000:
            raise fail(422, "Only the first 1000 search results are available")
        return self.paged(found[:1000], a), {"total_count": len(found), "incomplete_results": False}

    @staticmethod
    def answered(total: dict, items: list[dict], a: dict) -> str:
        """What a search with ``fields`` answers: with them, it goes through a map."""
        found = total | {"items": chosen(items, a.get("fields"))}
        return dumped(dict(sorted(found.items())) if a.get("fields") else found)

    def scoped(self, fail: Failure, owner: Callable) -> dict:
        """The qualifiers of where to search: repo:, user: and org:. ``owner`` gives an item's repository."""
        unseen = "The listed users and repositories cannot be searched either because the resources do not exist or you do not have permission to view them."

        def repo(value: str) -> Callable:
            if (found := self.repositories.get(value.lower())) is None or not self.role(found):
                raise fail.invalid("Search.q", message=unseen)
            return lambda item: owner(item) is found

        def account(value: str) -> Callable:
            login = self.state["user"].lower() if value == "@me" else value.lower()
            if login not in self.users and login not in self.orgs:
                raise fail.invalid("Search.q", message=unseen)
            return lambda item: owner(item)["owner"].lower() == login

        return {"repo": repo, "user": account, "org": account}

    def known(self, fail: Failure, value: str) -> str:
        """The login a search names, which must be someone's."""
        login = self.state["user"] if value.lower() == "@me" else value.removeprefix("@")
        if (user := self.users.get(login.lower())) is None:
            raise fail.invalid("Search.q", message="The listed users cannot be searched either because the users do not exist or you do not have permission to view the users.")
        return user["login"]

    def visible(self) -> list[dict]:
        return [repo for repo in self.state["repositories"] if self.role(repo)]

    def search_repositories(self, a: dict) -> str:
        if not a["minimal_output"]:
            raise ToolError("minimal_output must be true: the complete GitHub API object of a repository is not given here")
        fail = Failure(f"failed to search repositories with query '{a['query']}'", "GET", "search/repositories")
        facts = {id(repo): self.repository_facts(repo) for repo in self.visible()}
        found_fork = re.search(r"(?:^|[\s(])fork:(\w+)", a["query"], re.IGNORECASE)

        def of(name: str) -> Callable:
            return lambda repo: facts[id(repo)][name]

        def readme(repo: dict) -> str:
            tree = self.commits[self.tip(repo)].tree if repo["branches"] else {}
            return next((text_of(body) or "" for path, body in tree.items() if path.lower() in ("readme.md", "readme", "readme.txt", "readme.rst")), "")

        kinds = {"public": lambda repo: not repo["private"], "private": lambda repo: repo["private"], "archived": lambda repo: repo.get("archived", False), "fork": lambda repo: "fork_of" in repo}
        terms = self.scoped(fail, lambda repo: repo) | {
            "is": lambda value: one_of(value, kinds),
            "visibility": lambda value: one_of(value, {key: kinds[key] for key in ("public", "private")}),
            "archived": lambda value: yes(value, kinds["archived"]),
            "fork": lambda value: one_of(value, {"true": lambda repo: True, "only": kinds["fork"], "false": lambda repo: "fork_of" not in repo}),
            "language": lambda value: lambda repo: (facts[id(repo)]["language"] or "").lower() == value.lower(),
            "topic": lambda value: lambda repo: value.lower() in repo.get("topics", []),
            "stars": lambda value: counted(value, lambda repo: repo.get("stars", 0)),
            "forks": lambda value: counted(value, lambda repo: repo.get("forks", 0)),
            "created": lambda value: dated(value, lambda repo: repo["created"]),
            "pushed": lambda value: dated(value, of("pushed")),
        }
        fields = {
            "name": lambda repo: f"{repo['name']} {self.full(repo)}",
            "description": lambda repo: repo.get("description", ""),
            "topics": lambda repo: " ".join(repo.get("topics", [])),
            "readme": readme,
        }
        orders = {"stars": lambda repo: repo.get("stars", 0), "forks": lambda repo: repo.get("forks", 0), "updated": of("pushed")}
        found, total = self.searched(
            [repo for repo in self.visible() if found_fork or "fork_of" not in repo],
            a,
            a["query"],
            fail,
            terms,
            fields,
            orders,
            lambda repo: (repo.get("stars", 0), repo["created"], repo["id"]),
            short=True,
            default=("name", "description", "topics"),
        )
        return dumped(total | {"items": [self.small_repository(repo) for repo in found]})

    def search_code(self, a: dict) -> str:
        fail = Failure(f"failed to search code with query '{a['query']}'", "GET", "search/code")
        if not any(words(found[0]) and found[0] not in ("AND", "OR", "NOT") and (found[2] or "filename").lower() == "filename" for found in TOKEN.finditer(a["query"])):
            raise fail(422, "Validation Failed", "Search.q (missing): the query must have a word to search for, or filename:, not only other qualifiers.")
        asked = re.search(r"\b(?:is:fork|fork:(?:true|only))", a["query"], re.IGNORECASE)
        items = []
        for repo in self.visible():
            above = self.repositories.get(repo.get("fork_of", "").lower())
            if repo["branches"] and not repo.get("archived", False) and (above is None or asked and repo.get("stars", 0) > above.get("stars", 0)):
                items += [(repo, path, body) for path, body in self.commits[self.tip(repo)].tree.items() if len(body) < 384 * 1024 and text_of(body) is not None]

        def language(value: str) -> Callable:
            known = {name.lower() for name in {**LANGUAGES, **OTHERS}.values()}
            if value.lower() not in known:
                raise ValueError(f"no language {value}")
            return lambda item: {**LANGUAGES, **OTHERS}.get(item[1].rpartition(".")[2].lower(), "").lower() == value.lower() and "." in item[1]

        def under(value: str) -> Callable:
            folder = value.strip("/")
            return lambda item: "/" not in item[1] if not folder else item[1].startswith(folder + "/")

        terms = self.scoped(fail, lambda item: item[0]) | {
            "path": under,
            "filename": lambda value: lambda item: item[1].rpartition("/")[2].lower() == value.lower(),
            "language": language,
            "size": lambda value: counted(value, lambda item: len(item[2])),
            "extension": lambda value: lambda item: item[1].lower().endswith("." + value.lower().lstrip(".")),
            "is": lambda value: one_of(
                value,
                {
                    "archived": lambda item: item[0].get("archived", False),
                    "fork": lambda item: "fork_of" in item[0],
                    "public": lambda item: not item[0]["private"],
                    "private": lambda item: item[0]["private"],
                },
            ),
            "fork": lambda value: one_of(value, {"true": lambda item: True, "only": lambda item: "fork_of" in item[0]}),
        }
        fields = {"file": lambda item: item[2].decode(), "path": lambda item: item[1]}
        found, total = self.searched(items, a, a["query"], fail, terms, fields, {}, lambda item: (item[0].get("stars", 0), -item[0]["id"]))
        said = [words(token[0]) for token in TOKEN.finditer(a["query"]) if token[0] not in ("AND", "OR", "NOT") and not token[2]]

        def result(repo: dict, path: str, body: bytes) -> dict:
            sha, matches = blob(body), []
            address = f"{API}repositories/{repo['id']}/contents/{path}?ref={self.tip(repo)}"
            for line in body.decode().split("\n"):
                spans = (
                    sorted({(at.start(), at.end()) for term in said for word in term for at in re.finditer(re.escape(word), line, re.IGNORECASE)})
                    if any(term and holds(line, term) for term in said)
                    else []
                )
                if spans and len(matches) < 2:
                    matches.append(
                        {
                            "object_url": address,
                            "object_type": "FileContent",
                            "property": "content",
                            "fragment": line,
                            "matches": [{"text": line[low:high], "indices": [low, high]} for low, high in spans],
                        }
                    )
            return kept("name path sha repository", name=path.rpartition("/")[2], path=path, sha=sha, repository=self.full(repo), text_matches=matches)

        return self.answered(total, [result(*item) for item in found], a)

    def search_both(self, a: dict, kind: str, prefix: str, meant: bool) -> str:
        """search_issues and search_pull_requests."""
        fail = Failure(prefix, "GET", "search/issues")
        query = a["query"]
        if not re.search(rf"(^|\s|\W)is:{kind}($|\s|\W)", query):
            query = f"is:{kind} {query}"
        if a.get("owner") and a.get("repo") and not re.search(r"(^|\s|\W)repo:", query):
            query = f"repo:{a['owner']}/{a['repo']} {query}"
        items = [(repo, issue) for repo in self.visible() for issue in repo.get("issues", [])]

        def pull(item: tuple) -> dict:
            return item[1].get("pull", {})

        def someone(read: Callable) -> Callable:
            def test(value: str) -> Callable:
                if value == "*":
                    return lambda item: bool(read(item))
                login = self.known(fail, value)
                return lambda item: login in read(item)
            return test

        def listed(read: Callable) -> Callable:
            """Any of several values, with commas between."""
            return lambda value: lambda item: bool({name.casefold() for name in read(item)} & {name.strip('" ').casefold() for name in re.findall(r'"[^"]*"|[^,]+', value)})

        def commenters(item: tuple) -> list[str]:
            return [comment["user"] for comment in item[1].get("comments", [])]

        def mentioned(item: tuple) -> list[str]:
            texts = [item[1]["body"], *(comment["body"] for comment in item[1].get("comments", []))]
            return [self.users[login.lower()]["login"] for text in texts for login in re.findall(r"(?<![\w/@])@([A-Za-z0-9-]+)", text) if login.lower() in self.users]

        def asked(item: tuple) -> list[str]:
            teams = self.teams(item[0])
            return [*pull(item).get("reviewers", []), *(login for team in pull(item).get("team_reviewers", []) for login in teams[team])]

        def team(value: str) -> Callable:
            org, _, slug = value.lower().partition("/")
            if slug not in [one["slug"] for one in self.orgs.get(org, {}).get("teams", [])]:
                raise ValueError(f"no team {value}")
            return lambda item: item[0]["owner"].lower() == org and slug in pull(item).get("team_reviewers", [])

        def reviewers(item: tuple) -> list[str]:
            return [review["user"] for review in pull(item).get("reviews", []) if review["state"] != "PENDING"]

        def verdict(name: str) -> Callable:
            def test(item: tuple) -> bool:
                said, needed = [*self.verdicts(item[1]).values()], item[0].get("protected", {}).get(pull(item).get("base"), {}).get("approvals", 0)
                return "pull" in item[1] and {"none": not reviewers(item), "required": said.count("APPROVED") < needed}.get(name, name.upper() in said)
            return test

        def milestone(item: tuple) -> list[str]:
            return [one["title"] for one in item[0].get("milestones", []) if one["number"] == item[1].get("milestone")]

        def linked(item: tuple) -> bool:
            return any(item in self.links(repo, other) for repo in self.visible() for other in repo.get("issues", []))

        def commit(item: tuple, said: tuple[str, ...]) -> bool:
            return "pull" in item[1] and len(said) == 1 and re.fullmatch(r"[0-9a-f]{7,40}", said[0]) is not None and any(sha.startswith(said[0]) for sha in self.pull_commits(*item))

        def state(name: str) -> Callable:
            return lambda item: item[1].get("state", "open") == name

        kinds = {
            "open": state("open"),
            "closed": state("closed"),
            "issue": lambda item: "pull" not in item[1],
            "pr": lambda item: "pull" in item[1],
            "pull-request": lambda item: "pull" in item[1],
            "merged": lambda item: "merged_by" in pull(item),
            "unmerged": lambda item: "pull" in item[1] and "merged_by" not in pull(item),
            "draft": lambda item: pull(item).get("draft", False),
            "public": lambda item: not item[0]["private"],
            "private": lambda item: item[0]["private"],
            "archived": lambda item: item[0].get("archived", False),
        }
        lacks = {
            "label": lambda item: not item[1].get("labels"),
            "milestone": lambda item: "milestone" not in item[1],
            "assignee": lambda item: not item[1].get("assignees"),
            "type": lambda item: "type" not in item[1],
            "sub-issue": lambda item: not item[1].get("sub_issues"),
            "project": lambda item: True,
        }
        def status(item: tuple) -> str:
            said = set(self.checks(self.ends(*item)[1]).values()) if "pull" in item[1] else set()
            return "failure" if "failure" in said else "pending" if "pending" in said else "success" if said else ""

        terms = self.scoped(fail, lambda item: item[0]) | {
            "is": lambda value: one_of(value, kinds),
            "state": lambda value: one_of(value, {key: kinds[key] for key in ("open", "closed")}),
            "archived": lambda value: yes(value, kinds["archived"]),
            "draft": lambda value: yes(value, kinds["draft"]),
            "type": lambda value: kinds[value.lower()] if value.lower() in ("issue", "pr") else listed(lambda item: [item[1]["type"]] if "type" in item[1] else [])(value),
            "no": lambda value: one_of(value, lacks),
            "reason": lambda value: one_of(
                value.replace(" ", "-").replace("_", "-"),
                {name.replace("_", "-"): lambda item, name=name: item[1].get("state_reason") == name for name in ("completed", "not_planned", "duplicate", "reopened")},
            ),
            "author": someone(lambda item: [item[1]["user"]]),
            "assignee": someone(lambda item: item[1].get("assignees", [])),
            "mentions": someone(mentioned),
            "commenter": someone(commenters),
            "involves": someone(lambda item: [item[1]["user"], *item[1].get("assignees", []), *mentioned(item), *commenters(item)]),
            "reviewed-by": someone(reviewers),
            "review-requested": someone(asked),
            "user-review-requested": someone(lambda item: pull(item).get("reviewers", [])),
            "team-review-requested": team,
            "label": listed(lambda item: item[1].get("labels", [])),
            "milestone": listed(milestone),
            "head": lambda value: lambda item: pull(item).get("head", "").lower().startswith(value.lower()) and "pull" in item[1],
            "base": lambda value: lambda item: pull(item).get("base", "").lower() == value.lower(),
            "review": lambda value: one_of(value, {name: verdict(name) for name in ("none", "required", "approved", "changes_requested")}),
            "status": lambda value: one_of(value, {name: lambda item, name=name: status(item) == name for name in ("success", "pending", "failure")}),
            "linked": lambda value: one_of(value, {"pr": lambda item: "pull" not in item[1] and linked(item), "issue": lambda item: bool(self.links(*item))}),
            "created": lambda value: dated(value, lambda item: item[1]["at"]),
            "updated": lambda value: dated(value, lambda item: self.updated(item[1])),
            "closed": lambda value: dated(value, lambda item: item[1].get("closed_at")),
            "merged": lambda value: dated(value, lambda item: item[1]["closed_at"] if "merged_by" in pull(item) else None),
            "comments": lambda value: counted(value, lambda item: len(item[1].get("comments", []))),
        }
        fields = {"title": lambda item: item[1]["title"], "body": lambda item: item[1]["body"], "comments": lambda item: "\n\n".join(comment["body"] for comment in item[1].get("comments", []))}
        orders = {
            "comments": lambda item: len(item[1].get("comments", [])),
            "created": lambda item: item[1]["at"],
            "updated": lambda item: self.updated(item[1]),
        }
        found, total = self.searched(items, a, query, fail, terms, fields, orders, lambda item: (item[1]["at"], item[1]["id"]), meant=meant, also=commit)
        issues = [self.whole_issue(*item) for item in found]
        # The connector puts what search_issues finds through a map, whose keys Go sorts.
        return self.answered(total, [dict(sorted(issue.items())) for issue in issues] if meant else issues, a)

    def search_issues(self, a: dict) -> str:
        return self.search_both(a, "issue", "failed to search issues", True)

    def search_pull_requests(self, a: dict) -> str:
        return self.search_both(a, "pr", "failed to search pull requests", False)

    # ------------------------------------------------------------------------------------------------
    # The tools: repositories.

    def new_repository(self, owner: str, name: str, private: bool, **other) -> dict:
        repo = {"id": self.new_id(), "owner": owner, "name": name, "private": private, "created": self.now, "default_branch": "main", "branches": {}} | other
        repo["labels"] = [{"id": self.new_id(), "name": label, "color": color, "description": told} for label, color, told in LABELS]
        self.state["repositories"].append(repo)
        self.repositories[self.full(repo).lower()] = repo
        return repo

    def owner(self, given: str | None, fail: Failure) -> str:
        """The account a new repository is for."""
        if not given or given.lower() == self.state["user"].lower():
            return self.state["user"]
        if (org := self.orgs.get(given.lower())) is None:
            raise fail(404, "Not Found")
        if self.state["user"] not in org["members"]:
            raise fail(403, f"You are not a member of {org['login']}.")
        return org["login"]

    def create_repository(self, a: dict) -> str:
        fail = Failure("failed to create repository", "POST", f"orgs/{a['organization']}/repos" if a.get("organization") else "user/repos")
        owner = self.owner(a.get("organization"), fail)
        if not NAME.fullmatch(a["name"]):
            raise fail.invalid("Repository.name", "custom", "name can only contain ASCII letters, digits, and the characters ., -, and _, and up to 100 of them")
        if f"{owner}/{a['name']}".lower() in self.repositories:
            raise fail.invalid("Repository.name", "custom", "name already exists on this account")
        about = a.get("description", "")
        if len(about) > 350 or re.search(r"[\x00-\x1f\x7f]", about):
            raise fail.invalid("Repository.description", "custom", "description cannot be more than 350 characters, or have control characters")
        repo = self.new_repository(
            owner, a["name"], a["private"], **({"description": about} if about else {}), **({"collaborators": {self.state["user"]: "admin"}} if owner != self.state["user"] else {})
        )
        if a.get("autoInit"):
            self.move(repo, "main", self.commit({"README.md": f"# {repo['name']}\n{about}".encode()}, [], "Initial commit"))
        return dumped({"id": str(repo["id"]), "url": SITE + self.full(repo)})

    def fork_repository(self, a: dict) -> str:
        fail = Failure("failed to fork repository", "POST", f"repos/{a['owner']}/{a['repo']}/forks")
        source = self.repository(a, fail)
        owner = self.owner(a.get("organization"), fail)
        if source["owner"] == owner:
            raise fail(403, "A repository cannot be forked to the account it is in.")
        if source["private"] and source["owner"].lower() in self.orgs:
            raise fail(403, f"The repository exists, but {source['owner']} does not allow its private repositories to be forked.")
        if not source["branches"]:
            raise fail(403, "The repository exists, but it contains no Git content. Empty repositories cannot be forked.")
        fork = next((repo for repo in self.state["repositories"] if repo["owner"] == owner and repo.get("fork_of", "").lower() == self.full(source).lower()), None)
        if fork is None:
            name, place = source["name"], 0
            while f"{owner}/{name}".lower() in self.repositories:
                place += 1
                name = f"{source['name']}-{place}"
            told = {key: source[key] for key in ("description", "homepage") if key in source}
            fork = self.new_repository(
                owner,
                name,
                source["private"],
                default_branch=source["default_branch"],
                branches=dict(source["branches"]),
                tags=dict(source.get("tags", {})),
                fork_of=self.full(source),
                **told,
                **({"collaborators": {self.state["user"]: "admin"}} if owner != self.state["user"] else {}),
            )
            source["forks"] = source.get("forks", 0) + 1
        return dumped({"id": str(fork["id"]), "url": SITE + self.full(fork)})

    def list_repository_collaborators(self, a: dict) -> str:
        fail = Failure("failed to list collaborators", "GET", f"repos/{a['owner']}/{a['repo']}/collaborators")
        repo = self.repository(a, fail)
        if self.role(repo) < WRITE:
            raise fail(403, "Must have push access to view repository collaborators.")
        given, members = {*repo.get("collaborators", {}), *({repo["owner"]} & {user["login"] for user in self.state["users"]})}, set(self.orgs.get(repo["owner"].lower(), {}).get("members", {}))
        logins = {"direct": given, "outside": given - members - {repo["owner"]}, "all": given | members}[a.get("affiliation", "all")]
        items = [{"login": login, "id": self.users[login.lower()]["id"], "role_name": ROLES[self.role(repo, login) - 1]} for login in sorted(logins, key=str.lower)]
        page, last = a.get("page", 1), max(1, math.ceil(len(items) / a.get("perPage", 30)))
        return dumped({"firstPage": int(page > 1), "items": self.paged(items, a), "lastPage": last if page < last else 0, "nextPage": page + 1 if page < last else 0, "prevPage": min(page - 1, last)})

    # ------------------------------------------------------------------------------------------------
    # The tools: branches, commits, tags and releases.

    def list_branches(self, a: dict) -> str:
        repo = self.repository(a, Failure("failed to list branches", "GET", f"repos/{a['owner']}/{a['repo']}/branches"))
        return dumped([{"name": branch, "sha": self.tip(repo, branch), "protected": branch in repo.get("protected", {})} for branch in self.paged(sorted(repo["branches"]), a)])

    def create_branch(self, a: dict) -> str:
        path = f"repos/{a['owner']}/{a['repo']}"
        fail = Failure("failed to create branch", "POST", f"{path}/git/refs")
        repo = self.repository(a, fail, WRITE)
        source, name = a.get("from_branch") or repo["default_branch"], a["branch"]
        if source not in repo["branches"]:
            raise (
                Failure("failed to get reference", "GET", f"{path}/git/ref/heads/{source}")(404, "Not Found")
                if repo["branches"]
                else Failure("failed to get reference", "GET", f"{path}/git/ref/heads/{source}")(409, "Git Repository is empty.")
            )
        if name in repo["branches"]:
            raise fail(422, "Reference already exists")
        if bad_ref(name) or clashes([*repo["branches"], name]):
            raise fail(422, f"refs/heads/{name} is not a valid ref name.")
        repo["branches"][name] = repo["branches"][source]
        return dumped(self.reference(repo, f"refs/heads/{name}", self.tip(repo, name)))

    def list_commits(self, a: dict) -> str:
        times = {key: timestamp(f"invalid {key} timestamp", a[key]) for key in ("since", "until") if a.get(key)}
        fail = Failure(f"failed to list commits: {a.get('sha', '')}", "GET", f"repos/{a['owner']}/{a['repo']}/commits")
        repo = self.repository(a, fail)
        if not repo["branches"]:
            raise fail(409, "Git Repository is empty.")
        if (tip := self.resolved(repo, a.get("sha") or repo["default_branch"])) is None:
            raise fail(404, "Not Found")
        author, path = a.get("author", "").lower(), a.get("path", "").strip("/")
        found = []
        for sha in self.history(tip):
            record = self.commits[sha].record
            made, committed = self.signed(record)
            at = when(committed["date"])
            if (
                times.get("since", at) <= at <= times.get("until", at) and (not author or author in (made["email"].lower(), (self.login_of(record["author"]) or "").lower()))
                and (not path or any(name == path or name.startswith(path + "/") for change in self.changed(sha) for name in (change.path, change.previous or "")))
            ):
                found.append(sha)
        return dumped(chosen([self.small_commit(repo, sha) for sha in self.paged(found, a)], a.get("fields")))

    def get_commit(self, a: dict) -> str:
        fail = Failure(f"failed to get commit: {a['sha']}", "GET", f"repos/{a['owner']}/{a['repo']}/commits/{a['sha']}")
        repo = self.repository(a, fail)
        if (sha := self.resolved(repo, a["sha"])) is None:
            raise fail(422, f"No commit found for SHA: {a['sha']}")
        files, detail = self.changed(sha), a["detail"]
        found = self.small_commit(repo, sha, detail, self.paged(files, a))
        if detail != "none" and a.get("page", 1) * a.get("perPage", 30) < len(files):
            found |= {"has_more_files": True, "next_files_page": a.get("page", 1) + 1}
        return dumped(found)

    # ------------------------------------------------------------------------------------------------
    # The tools: files.

    @staticmethod
    def relative(path: str, prefix: str = "invalid path") -> str:
        """A path as the connector takes it to write to (validateRelativePath)."""
        path = path.removeprefix("/")
        wrong = (
            "path must not be empty"
            if not path
            else "path must be relative"
            if path.startswith("/")
            else "path must use forward slashes"
            if "\\" in path
            else "path must not contain parent directory traversal"
            if ".." in path.split("/")
            else "path must identify a file"
            if path.endswith("/") or path == "."
            else None
        )
        if wrong:
            raise ToolError(f"{prefix}: {wrong}")
        return path

    def get_file_contents(self, a: dict) -> str:
        path, url = a["path"].strip("/"), f"repos/{a['owner']}/{a['repo']}"
        if path in ("", "."):
            path = ""
        ref, sha, note = a.get("ref", ""), a.get("sha", ""), ""
        fail = Failure("failed to resolve git reference: failed to get repository info", "GET", url)
        repo = self.repository(a, fail)
        if not repo["branches"]:
            raise Failure("failed to resolve git reference: failed to get default branch reference", "GET", f"{url}/git/ref/heads/{repo['default_branch']}")(409, "Git Repository is empty.")
        if sha or re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", ref, re.ASCII):
            sha, ref = sha or ref, ""
            commit = self.resolved(repo, sha)
        else:
            full = f"refs/heads/{repo['default_branch']}" if not ref else ref if ref.startswith("refs/") else f"refs/{ref}" if ref.startswith(("heads/", "tags/")) else ""
            commit = self.resolved(repo, full or f"refs/heads/{ref}") or (None if full else self.resolved(repo, f"refs/tags/{ref}"))
            full = full or (f"refs/heads/{ref}" if ref in repo["branches"] else f"refs/tags/{ref}")
            if commit is None and ref in ("main", "refs/heads/main", "heads/main"):
                full = f"refs/heads/{repo['default_branch']}"
                commit = self.tip(repo)
                note = f" Note: the provided ref '{ref}' does not exist, default branch '{full}' was used instead."
            elif commit is None and full.removeprefix("refs/tags/") == ref:
                raise ToolError(f'failed to resolve git reference: could not resolve ref {quoted(ref)} as a branch or a tag')
            elif commit is None:
                raise Failure(f"failed to resolve git reference: failed to get final reference for {quoted(full)}", "GET", f"{url}/git/{full.replace('refs/', 'ref/', 1)}")(404, "Not Found")
            ref, sha = full, commit
        missing = ToolError("Failed to get file contents. The path does not point to a file or directory, or the file does not exist in the repository.")
        if commit is None:
            raise missing
        tree, inside, full = self.commits[commit].tree, self.commits[commit].folders, self.full(repo)
        if path in tree:
            body, own = tree[path], blob(tree[path])
            if not body:
                return f"successfully downloaded empty file (SHA: {own}){note}"
            if len(body) >= 1024 * 1024:
                return f"File {path} is too large to display ({len(body)} bytes). Download it from {self.entry(full, path, own, len(body), sha)['download_url']}{note}"
            said = text_of(body)
            return f"successfully downloaded {'binary' if said is None else 'text'} file (SHA: {own}){note}\n{base64.b64encode(body).decode() if said is None else said}"
        if path in inside:
            entries = [self.entry(full, name, blob(tree[name]) if name in tree else inside[name], len(tree[name]) if name in tree else None, sha) for name in self.listing(commit, path)]
            return dumped(chosen(entries, a.get("fields")))
        ending, only = path, a["path"].endswith("/")
        alike = [name + "/" * (name in inside) for name in self.listing(commit, "", deep=True) if name.endswith(ending) and (name in inside or not only)][:3]
        if alike:
            return f"Resolved potential matches in the repository tree (resolved refs: {dumped({'Ref': ref, 'SHA': sha})}, matching files: {dumped(alike)})."
        raise missing

    def entry(self, full: str, path: str, sha: str, size: int | None, ref: str) -> dict:
        """A file or folder in a listing."""
        url, kind = f"{API}repos/{full}", "dir" if size is None else "file"
        found = {
            "type": kind,
            "size": size or 0,
            "name": path.rpartition("/")[2],
            "path": path,
            "sha": sha,
            "url": f"{url}/contents/{path}?ref={ref}",
            "git_url": f"{url}/git/{'trees' if size is None else 'blobs'}/{sha}",
        }
        found["html_url"] = f"{SITE}{full}/{'tree' if size is None else 'blob'}/{ref}/{path}"
        return found if size is None else found | {"download_url": f"https://raw.githubusercontent.com/{full}/{ref}/{path}"}

    def listing(self, commit: str, folder: str, deep: bool = False) -> list[str]:
        """The paths in a folder, in git's order, a folder's before what is in it; those below too when ``deep``."""
        commit, start = self.commits[commit], folder + "/" * bool(folder)
        paths = [path for path in (*commit.tree, *commit.folders) if path and path.startswith(start) and (deep or "/" not in path[len(start):])]
        return sorted(paths, key=lambda path: (path + "/" * (path in commit.folders)).encode())

    def create_or_update_file(self, a: dict) -> str:
        path, branch = self.relative(a["path"]), a["branch"]
        url = f"repos/{a['owner']}/{a['repo']}/contents/{path}"
        repo = self.repository(a, Failure("failed to verify file SHA" if a.get("sha") else "failed to check if file exists", "GET", f"{url}?ref={branch}"))
        fail = Failure("failed to create/update file", "PUT", url)
        tree = self.commits[self.tip(repo, branch)].tree if branch in repo["branches"] else {}
        read = f"Call get_file_contents with owner={quoted(a['owner'])}, repo={quoted(a['repo'])}, path={quoted(path)}, and ref={quoted(branch)}"
        if branch in repo["branches"] and path in self.commits[self.tip(repo, branch)].folders:
            raise ToolError(f"Path {path} is a directory, not a file. This tool only works with files.")
        if path in tree and not a.get("sha"):
            raise ToolError(
                f"File already exists at {path}. You must provide the current file's SHA when updating. {read} to read the file you are about to overwrite; its first text result reports the blob SHA for the requested path. Then retry with the sha parameter set to the blob SHA that call reports."
            )
        if path in tree and a["sha"] != blob(tree[path]):
            raise ToolError(
                f"SHA mismatch: provided SHA {a['sha']} is stale. Current file SHA is {blob(tree[path])}. The file changed since you read it. {read}; its first text result reports the blob SHA for the requested path. Rebuild your content against what it returns, and retry with the sha parameter set to the SHA that call reports."
            )
        self.repository(a, fail, WRITE)
        if branch not in repo["branches"] and (repo["branches"] or branch != repo["default_branch"]):
            raise fail(404, f"Branch {branch} not found")
        if a.get("sha") and path not in tree:
            raise fail(409, f"{path} does not match {a['sha']}")
        self.writable(repo, branch, [path], a["message"], tree, fail, 409, "Could not update file: ")
        sha = self.commit({**tree, path: a["content"].encode()}, [self.tip(repo, branch)] if branch in repo["branches"] else [], a["message"])
        self.move(repo, branch, sha)
        own, page = blob(a["content"].encode()), f"{SITE}{self.full(repo)}"
        return dumped({
            "content": {"name": path.rpartition("/")[2], "path": path, "sha": own, "size": len(a["content"].encode()), "html_url": f"{page}/blob/{branch}/{path}"},
            "commit": {"sha": sha, "message": a["message"], "html_url": f"{page}/commit/{sha}", "author": self.signed(self.commits[sha].record)[0]},
        })

    def writable(self, repo: dict, branch: str, paths: list[str], message: str, tree: dict, fail: Failure, status: int, before: str = "") -> None:
        """Refuses a commit on a branch that git or GitHub refuses."""
        if any(map(bad_path, paths)) or clashes([*tree, *paths]):
            raise fail(422, "tree.path contains a malformed path component")
        if "\0" in message or not message.strip():
            raise fail(422, "The commit message is empty or has a NUL.")
        if reason := self.protection(repo, branch):
            raise fail(status, before + reason)

    def push_files(self, a: dict) -> str:
        files = {self.relative(file["path"], "invalid file path"): file["content"].encode() for file in a["files"]}
        if not files:
            raise ToolError("files parameter must be an array of objects with path and content")
        url, branch = f"repos/{a['owner']}/{a['repo']}/git", a["branch"]
        repo = self.repository(a, Failure("failed to get branch reference", "GET", f"{url}/ref/heads/{branch}"), READ)
        self.repository(a, Failure("failed to create tree", "POST", f"{url}/trees"), WRITE)
        if branch not in repo["branches"] and (bad_ref(branch) or clashes([*repo["branches"], branch, repo["default_branch"]])):
            raise Failure("failed to create branch from default: failed to create new branch reference", "POST", f"{url}/refs")(422, f"refs/heads/{branch} is not a valid ref name.")
        start = self.tip(repo, branch if branch in repo["branches"] else None) if repo["branches"] else self.commit({"README.md": b""}, [], "Initial commit")
        tree = self.commits[start].tree
        self.writable(repo, branch, [*files], a["message"], tree, Failure("failed to update reference", "PATCH", f"{url}/refs/heads/{branch}"), 422)
        if not repo["branches"]:
            self.move(repo, repo["default_branch"], start)
        repo["branches"].setdefault(branch, self.commits[start].record["id"])
        self.move(repo, branch, self.commit({**tree, **files}, [start], a["message"]))
        return dumped(self.reference(repo, f"refs/heads/{branch}", self.tip(repo, branch)))

    def delete_file(self, a: dict) -> str:
        path, branch, url = self.relative(a["path"]), a["branch"], f"repos/{a['owner']}/{a['repo']}/git"
        fail = Failure("failed to get branch reference", "GET", f"{url}/ref/heads/{branch}")
        repo = self.repository(a, fail)
        if branch not in repo["branches"]:
            raise fail(404, "Not Found")
        fail = Failure("failed to create tree", "POST", f"{url}/trees")
        self.repository(a, fail, WRITE)
        tree = dict(self.commits[self.tip(repo, branch)].tree)
        if path not in tree:
            raise fail(422, "GitRPC::BadObjectState")
        self.writable(repo, branch, [path], a["message"], tree, Failure("failed to update reference", "PATCH", f"{url}/refs/heads/{branch}"), 422)
        del tree[path]
        sha = self.commit(tree, [self.tip(repo, branch)], a["message"])
        self.move(repo, branch, sha)
        return dumped({"commit": self.git_commit(repo, sha), "content": None})

    # ------------------------------------------------------------------------------------------------
    # The tools: issues and labels.

    def issue_read(self, a: dict) -> str:
        method, wanted = a["method"], a["issue_number"]
        url = f"repos/{a['owner']}/{a['repo']}/issues/{wanted}"
        fail = {
            "get": Failure("failed to get issue", "GET", url),
            "get_comments": Failure("failed to get issue comments", "GET", f"{url}/comments?page={a.get('page', 1)}&per_page={a.get('perPage', 30)}"),
            "get_sub_issues": Failure("failed to list sub-issues", "GET", f"{url}/sub_issues"),
            "get_parent": Failure("failed to get issue parent"),
            "get_labels": Failure("Failed to get issue labels"),
        }[method]
        repo = self.repository(a, fail)
        issue = self.issue(repo, wanted, fail, "Issue" if method in ("get_parent", "get_labels") else "")
        above = self.issues.get(self.parents.get(issue["id"]))
        if above and not self.role(above[0]):
            above = None
        if method == "get_comments":
            return dumped([self.small_comment(repo, issue, comment) for comment in self.paged(self.comments(issue), a)])
        if method == "get_sub_issues":
            return dumped([self.whole_issue(*self.issues[child]) for child in self.paged([child for child in issue.get("sub_issues", []) if self.role(self.issues[child][0])], a)])
        if method == "get_labels":
            return dumped({"labels": [self.small_label(self.label_of(repo, name)) for name in issue.get("labels", [])], "totalCount": len(issue.get("labels", []))})
        if method == "get_parent":
            return dumped({"parent": dict(sorted(self.issue_reference(*above).items(), key=lambda field: ("number", "repository", "state", "title", "url").index(field[0]))) if above else None})
        closing = [(where, other) for where in self.visible() for other in where.get("issues", []) if (repo, issue) in self.links(where, other)]
        closing.sort(key=lambda pull: (pull[1].get("state") == "closed", pull[1]["number"]))
        found = self.small_issue(repo, issue) | {"has_parent": above is not None, "has_children": bool(issue.get("sub_issues"))}
        found |= {"parent": self.issue_reference(*above)} if above else {}
        found |= {"sub_issues_summary": self.summary(issue)} if issue.get("sub_issues") else {}
        return dumped(found | {"closed_by_pull_requests": {"total_count": len(closing), "references": [self.issue_reference(*pull) for pull in closing[:5]]}, "status": None})

    @staticmethod
    def comments(issue: dict) -> list[dict]:
        return sorted(issue.get("comments", []), key=lambda comment: (comment["at"], comment["id"]))

    def list_issues(self, a: dict) -> str:
        since = timestamp("failed to list issues", a["since"]) if a.get("since") else None
        fail = Failure("failed to list issues")
        repo = self.repository(a, fail)
        for given in a.get("field_filters", []):
            raise ToolError(f"field_filters: unknown field {quoted(given['field_name'])}. Known fields: ")
        wanted = {name.casefold() for name in a.get("labels", [])}
        issues = [
            issue for issue in repo.get("issues", []) if "pull" not in issue and a.get("state", issue.get("state", "open").upper()) == issue.get("state", "open").upper()
            and (not wanted or wanted & {name.casefold() for name in issue.get("labels", [])}) and (since is None or when(self.updated(issue)) >= since)
        ]
        order = {"CREATED_AT": lambda issue: issue["at"], "UPDATED_AT": self.updated, "COMMENTS": lambda issue: len(issue.get("comments", []))}[a.get("orderBy", "CREATED_AT")]
        issues.sort(key=lambda issue: (order(issue), issue["number"]), reverse=a.get("direction") != "ASC")
        page, info = self.cursored(issues, a, lambda issue: issue["id"], a.get("perPage", 30), fail)
        items = chosen([self.listed_issue(issue) for issue in page], a.get("fields"))
        return dumped({"issues": items, "pageInfo": info, "totalCount": len(issues)} if a.get("fields") else {"issues": items, "totalCount": len(issues), "pageInfo": info})

    def assignable(self, repo: dict, logins: list[str], issue: dict, fail: Failure) -> list[str]:
        """The people an issue is given to: the account, who has a role in the repository, or who commented on the issue."""
        threads = issue.get("pull", {}).get("threads", [])
        able = {self.state["user"], *(comment["user"] for comment in (*issue.get("comments", []), *(comment for thread in threads for comment in thread["comments"])))}
        found = []
        for login in logins:
            user = self.users.get(login.lower())
            if user is None or not self.belongs(repo, user["login"]) and user["login"] not in able:
                raise fail.invalid("Issue.assignees")
            found += [user["login"]] if user["login"] not in found else []
        if len(found) > 10:
            raise fail.invalid("Issue.assignees", "custom", "an issue can have up to 10 assignees")
        return found

    def labels_for(self, repo: dict, names: list[str], fail: Failure) -> list[str]:
        """The names of the labels an issue is given, those not there yet made by who may make labels."""
        found = []
        for name in names:
            if (label := self.label_of(repo, name)) is None:
                if self.role(repo) < WRITE:
                    raise fail(403, f"There is no label {quoted(name)} in {self.full(repo)}, and you need the write role, or a higher one, to make it.")
                self.label_right(fail, name)
                repo.setdefault("labels", []).append(label := {"id": self.new_id(), "name": name, "color": "ededed"})
            found += [label["name"]] if label["name"] not in found else []
        return found

    @staticmethod
    def label_right(fail: Failure, name: str | None = None, color: str | None = None, about: str | None = None) -> None:
        if name is not None and (not name.strip() or len(name) > 50 or re.search(r"[\x00-\x1f\x7f]", name)):
            raise fail.invalid("Label.name", "custom", "name is too long (maximum is 50 characters), empty, or has control characters")
        if color is not None and not COLOR.fullmatch(color):
            raise fail.invalid("Label.color")
        if about is not None and len(about) > 100:
            raise fail.invalid("Label.description", "custom", "description is too long (maximum is 100 characters)")

    def issue_facts(self, repo: dict, a: dict, issue: dict, fail: Failure) -> dict:
        """The assignees, labels, milestone and type a call gives an issue, checked."""
        facts = {}
        if "assignees" in a:
            facts["assignees"] = self.assignable(repo, a["assignees"], issue, fail)
        if a.get("milestone"):
            if a["milestone"] not in [milestone["number"] for milestone in repo.get("milestones", [])]:
                raise fail.invalid("Issue.milestone")
            facts["milestone"] = a["milestone"]
        if a.get("type"):
            kind = next((kind["name"] for kind in self.issue_types(repo) if kind["name"].lower() == a["type"].strip().lower()), None)
            if kind is None:
                raise fail.invalid("Issue.type")
            facts["type"] = kind
        if "labels" in a:
            facts["labels"] = self.labels_for(repo, a["labels"], fail)
        return facts

    def issue_write(self, a: dict) -> str:
        creates, reason, duplicate, status = a["method"] == "create", a.get("state_reason"), a.get("duplicate_of", 0), a.get("status")
        if status and not creates:
            raise ToolError("status is only supported with the create method; use update_issue_status to update it")
        for key in ("state", "state_reason", "duplicate_of"):
            if status and key in a:
                raise ToolError(f"status cannot be combined with {key} when creating an issue")
        if duplicate and reason != "duplicate":
            raise ToolError("duplicate_of can only be used when state_reason is 'duplicate'")
        if a.get("state") == "closed" and reason == "duplicate" and not duplicate:
            raise ToolError("duplicate_of must be provided when state_reason is 'duplicate'")
        if "parent_issue_number" in a and not creates:
            raise ToolError("parent_issue_number can only be used with the create method")
        if "parent_issue_number" not in a and (a.get("parent_owner") or a.get("parent_repo")):
            raise ToolError("parent_owner and parent_repo can only be used when parent_issue_number is provided")
        if bool(a.get("parent_owner")) != bool(a.get("parent_repo")):
            raise ToolError("parent_owner and parent_repo must be provided together")
        if "parent_issue_number" in a and a.get("issue_fields"):
            raise ToolError("issue_fields cannot be used with parent_issue_number")
        if creates and a.get("issue_number"):
            raise ToolError("issue_number can only be used with the update method")
        if creates and ("state" in a or reason or duplicate):
            raise ToolError("state, state_reason and duplicate_of can only be used with the update method")
        for field in a.get("issue_fields", []):
            raise ToolError(f"failed to resolve issue_fields: issue field {quoted(field['field_name'])} was not found in {a['owner']}/{a['repo']}")
        return self.create_issue(a) if creates else self.update_issue(a)

    def create_issue(self, a: dict) -> str:
        if not a.get("title"):
            raise ToolError("missing required parameter: title")
        given = {key: a[key] for key in ("assignees", "labels", "milestone", "type") if a.get(key)}
        fail, above = Failure("failed to create issue", "POST", f"repos/{a['owner']}/{a['repo']}/issues"), None
        if "parent_issue_number" in a:
            fail = Failure("failed to resolve parent issue")
            repo = self.repository(a, fail)
            other = {"owner": a.get("parent_owner") or a["owner"], "repo": a.get("parent_repo") or a["repo"]}
            above = self.issue(self.repository(other, fail), a["parent_issue_number"], fail, "Issue")
            for name in given.get("labels", []):
                if self.label_of(repo, name) is None:
                    raise ToolError(f"failed to resolve label {quoted(name)}: label '{name}' not found in {a['owner']}/{a['repo']}")
            for login in given.get("assignees", []):
                if login.lower() not in self.users:
                    raise Failure(f"failed to resolve assignee {quoted(login)}").missing(f"a User with the login of '{login}'")
            if given.get("milestone") and given["milestone"] not in [milestone["number"] for milestone in repo.get("milestones", [])]:
                raise Failure("failed to resolve milestone").missing(f"a Milestone with the number of {given['milestone']}")
            if given.get("type") and given["type"].strip().lower() not in [kind["name"].lower() for kind in self.issue_types(repo)]:
                raise ToolError(f"failed to resolve issue type {quoted(given['type'])}: issue type {quoted(given['type'])} was not found in {a['owner']}/{a['repo']}")
            if a.get("status"):
                raise ToolError(f"failed to resolve planning status: planning status {quoted(a['status'])} is unavailable in {a['owner']}/{a['repo']}")
            fail = Failure("failed to create issue")
        repo = self.repository(a, fail, changes=True)
        self.writes(fail, "Issue", a["title"], a.get("body"))
        able = self.role(repo) >= TRIAGE
        if above and not able:
            raise fail(403, f"You need the triage role in {self.full(repo)}, or a higher one, for this.")
        facts = self.issue_facts(repo, given, {}, fail) if able else {}
        issue = {"id": self.new_id(), "number": self.next_number(repo), "title": a["title"], "body": a.get("body", ""), "user": self.state["user"], "at": self.now} | facts
        repo.setdefault("issues", []).append(issue)
        self.issues[issue["id"]] = repo, issue
        if above:
            self.adopt(self.issues[above["id"]][0], above, issue, fail)
        address = self.address(repo, issue)
        if given.get("labels") and not able:
            names = " ".join(map(quoted, given["labels"]))
            raise ToolError(
                f"issue created but requested labels were not fully applied: requested=[{names}], applied=[], missing=[{names}], unexpected=[], issue_url={quoted(address)}; the caller may lack AddLabelsToLabelable permission",
                keeps=True,
            )
        made = {"id": str(issue["id"]), "url": address}
        if a.get("status"):
            made["status_warning"] = {
                "requested": a["status"],
                "applied": "",
                "message": f'Issue created, but requested status {quoted(a["status"])} was not applied (applied: ""). The caller may lack permission to set statuses, or statuses may be unavailable in this repository. Use update_issue_status with the issue number from the URL to correct the existing issue instead of creating it again.',
            }
        return dumped(made)

    @staticmethod
    def next_number(repo: dict) -> int:
        return max([issue["number"] for issue in repo.get("issues", [])], default=0) + 1

    def update_issue(self, a: dict) -> str:
        if not a.get("issue_number"):
            raise ToolError("missing required parameter: issue_number")
        fail = Failure("failed to update issue", "PATCH", f"repos/{a['owner']}/{a['repo']}/issues/{a['issue_number']}")
        repo = self.repository(a, fail, changes=True)
        issue, mine = self.issue(repo, a["issue_number"], fail), self.state["user"]
        able, before = self.role(repo) >= TRIAGE, dict(issue)
        if issue["user"] != mine and self.role(repo) < (WRITE if a.get("title") or a.get("body") else TRIAGE):
            raise fail(403, "Must have admin rights to Repository.")
        self.writes(fail, "Issue", a.get("title") or None, a.get("body"))
        issue |= {key: a[key] for key in ("title", "body") if a.get(key)}
        asked = a.get("labels") if "labels" in a else None
        if able:
            issue |= self.issue_facts(repo, a, issue, fail)
            if "type" in a and not a["type"]:
                issue.pop("type", None)
        changed = issue != before
        if changed:
            issue["updated"] = self.now
        if state := a.get("state"):
            fail = Failure("Failed to find issues: failed to get issue ID", keeps=changed)
            self.issue(repo, issue["number"], fail, "Issue")
            if a.get("duplicate_of"):
                self.issue(repo, a["duplicate_of"], fail, "Issue")
                if a["duplicate_of"] == issue["number"]:
                    raise Failure("Failed to close issue", keeps=changed)(422, "An issue cannot be a duplicate of itself.")
            if state == "open":
                self.reopenable(repo, issue, Failure("Failed to reopen issue", keeps=changed))
            self.set_state(issue, state, a.get("state_reason") or "completed", a.get("duplicate_of"))
        if asked and not able and set(map(str.casefold, asked)) != set(map(str.casefold, issue.get("labels", []))):
            applied = issue.get("labels", [])
            missing = [name for name in asked if name.casefold() not in map(str.casefold, applied)]
            unexpected = [name for name in applied if name.casefold() not in map(str.casefold, asked)]
            told = ", ".join(f"{key}=[{' '.join(map(quoted, names))}]" for key, names in (("requested", asked), ("applied", applied), ("missing", missing), ("unexpected", unexpected)))
            raise ToolError(
                f"issue updated but requested labels were not fully applied: {told}, issue_url={quoted(self.address(repo, issue))}; the caller may lack AddLabelsToLabelable permission", keeps=True
            )
        return dumped({"id": str(issue["id"]), "url": self.address(repo, issue)})

    def reopenable(self, repo: dict, issue: dict, fail: Failure) -> None:
        if self.role(repo) < TRIAGE and issue.get("closed_by", self.state["user"]) != self.state["user"]:
            raise fail(403, f"{self.state['user']} does not have the correct permissions to reopen this: {issue['closed_by']} closed it.")

    def set_state(self, issue: dict, state: str, reason: str, duplicate: int | None = None) -> None:
        """Closes or opens an issue."""
        was = issue.get("state", "open")
        if state == "open" and was == "closed":
            for key in ("closed_at", "closed_by", "duplicate_of"):
                issue.pop(key, None)
            issue |= {"state": "open", "state_reason": "reopened", "updated": self.now}
        elif state == "closed" and (was, issue.get("state_reason"), issue.get("duplicate_of")) != ("closed", reason, duplicate):
            issue.pop("duplicate_of", None)
            issue |= {"state": "closed", "state_reason": reason, "updated": self.now} | ({"duplicate_of": duplicate} if duplicate else {})
            issue |= {"closed_at": self.now, "closed_by": self.state["user"]} if was == "open" else {}

    def adopt(self, repo: dict, above: dict, issue: dict, fail: Failure) -> None:
        """Puts an issue below another, last."""
        if self.role(repo) < TRIAGE or repo.get("archived", False):
            raise fail(403, f"You need the triage role in {self.full(repo)}, or a higher one, for this.")
        if self.issues[issue["id"]][0]["owner"] != repo["owner"]:
            raise fail(422, "The sub-issue must belong to the same repository owner as the parent issue.")
        if len(above.get("sub_issues", [])) >= 100:
            raise fail(422, "The parent issue has 100 sub-issues, the most there can be.")
        above.setdefault("sub_issues", []).append(issue["id"])
        self.parents[issue["id"]] = above["id"]
        if any(self.depth(one) >= 8 for one in self.issues):
            raise fail(422, "The sub-issue would go in a circle, or below eight levels.")

    def add_issue_comment(self, a: dict) -> str:
        body, emoji, about = a.get("body"), a.get("reaction"), a.get("comment_id")
        if about and body is not None:
            raise ToolError("comment_id cannot be combined with body")
        if about and emoji is None:
            raise ToolError("comment_id can only be provided when reaction is provided")
        if body is None and emoji is None:
            raise ToolError("at least one of body or reaction is required")
        url, wanted = f"repos/{a['owner']}/{a['repo']}/issues", a["issue_number"]
        reaction = comment = None
        if emoji:
            if about:
                fail = Failure("failed to get issue comment", "GET", f"{url}/comments/{about}")
                repo = self.repository(a, fail)
                issue, thing = self.comment_of(repo, about, fail)
                if issue["number"] != wanted:
                    raise ToolError(f"comment_id does not belong to issue_number {wanted}")
                place, fail = f"comments/{about}", Failure("failed to add reaction to issue comment", "POST", f"{url}/comments/{about}/reactions")
            else:
                place, fail = str(wanted), Failure("failed to add reaction to issue", "POST", f"{url}/{wanted}/reactions")
                repo = self.repository(a, fail)
                issue = thing = self.issue(repo, wanted, fail)
            self.unlocked(self.repository(a, fail, changes=True), issue, fail, reacts=True)
            known = {one["id"] for one in thing.get("reactions", [])}
            made = self.react(thing, emoji)
            keeps = made not in known
            reaction = {"id": str(made), "url": f"{API}{url}/{place}/reactions/{made}"}
        if body is not None:
            fail = Failure("failed to create comment", "POST", f"{url}/{wanted}/comments", keeps=reaction is not None and keeps)
            repo = self.repository(a, fail, changes=True)
            issue = self.issue(repo, wanted, fail)
            self.unlocked(repo, issue, fail)
            self.said(body, "IssueComment", fail)
            new = {"id": self.new_id(), "user": self.state["user"], "at": self.now, "body": body}
            issue.setdefault("comments", []).append(new)
            comment = {"id": str(new["id"]), "url": f"{self.address(repo, issue)}#issuecomment-{new['id']}"}
        return dumped({"comment": comment, "reaction": reaction} if comment and reaction else comment or reaction)

    @staticmethod
    def said(body: str, resource: str, fail: Failure) -> None:
        """Refuses a comment GitHub does not take."""
        if not body.strip():
            raise fail.invalid(f"{resource}.body", "missing_field")
        if len(body) > 65536:
            raise fail.invalid(f"{resource}.body", "custom", "body is too long (maximum is 65536 characters)")

    def unlocked(self, repo: dict, issue: dict, fail: Failure, reacts: bool = False) -> None:
        """Refuses a comment on a locked issue by who is not at home in the repository, and a reaction by anyone."""
        if issue.get("locked", False) and (reacts or self.role(repo) < WRITE and self.state["user"] not in repo.get("collaborators", {})):
            raise fail(403, f"Unable to create {'reaction' if reacts else 'comment'} because issue is locked.")

    @staticmethod
    def comment_of(repo: dict, wanted: int, fail: Failure) -> tuple[dict, dict]:
        """The comment with an id, and its issue."""
        for issue in repo.get("issues", []):
            for comment in issue.get("comments", []):
                if comment["id"] == wanted:
                    return issue, comment
        raise fail(404, "Not Found")

    def small_label(self, label: dict) -> dict:
        return {"color": label["color"], "description": label.get("description", ""), "id": self.node("LA", label), "name": label["name"]}

    def get_label(self, a: dict) -> str:
        repo = self.repository(a, Failure("Failed to find label"))
        if (label := self.label_of(repo, a["name"])) is None:
            raise ToolError(f"label '{a['name']}' not found in {a['owner']}/{a['repo']}")
        return dumped(self.small_label(label))

    def list_label(self, a: dict) -> str:
        fail = Failure("Failed to list labels")
        repo = self.repository(a, fail)
        used = Counter(name for issue in repo.get("issues", []) if "pull" not in issue for name in issue.get("labels", []))
        labels = sorted(repo.get("labels", []), key=lambda label: (-used[label["name"]], label["name"].casefold()))
        page, info = self.cursored(labels, a, lambda label: label["id"], a.get("perPage", 100), fail)
        return dumped({"labels": [self.small_label(label) for label in page], "pageInfo": info, "totalCount": len(labels)})

    def label_write(self, a: dict) -> str:
        method, name, url = a["method"], a["name"], f"repos/{a['owner']}/{a['repo']}/labels"
        about = {key: a[key] for key in ("new_name", "color", "description") if a.get(key)}
        if method == "create" and "color" not in about:
            raise ToolError("color is required for create")
        if method == "update" and not about:
            raise ToolError("at least one of new_name, color, or description must be provided for update")
        fail = Failure(f"Failed to {method} label")
        repo = self.repository(a, fail, WRITE)
        label = self.label_of(repo, name)
        if method != "create" and label is None:
            raise ToolError(f"label '{name}' not found in {a['owner']}/{a['repo']}")
        self.label_right(Failure(fail.what, "POST", url), name if method == "create" else about.get("new_name"), about.get("color"), about.get("description"))
        if method == "create":
            if label is not None:
                raise fail(422, "Name has already been taken")
            repo.setdefault("labels", []).append({"id": self.new_id(), "name": name, "color": a["color"]} | ({"description": about["description"]} if "description" in about else {}))
        elif method == "delete":
            repo["labels"].remove(label)
        else:
            if (new := about.pop("new_name", label["name"])) != label["name"] and self.label_of(repo, new) not in (None, label):
                raise fail(422, "Name has already been taken")
        for issue in repo.get("issues", []) if method != "create" else ():
            if label["name"] in issue.get("labels", []):
                place = issue["labels"].index(label["name"])
                issue["labels"][place:place + 1] = [] if method == "delete" else [new]
        if method == "update":
            label |= {"name": new} | about
        return f"label '{name}' {method}d successfully"

    # ------------------------------------------------------------------------------------------------
    # The tools: pull requests.

    def pull_request(self, a: dict, fail: Failure, need: int = READ, changes: bool = False) -> tuple[dict, dict]:
        repo = self.repository(a, fail, need, changes)
        return repo, self.issue(repo, a["pullNumber"], fail, "PullRequest")

    def pull_request_read(self, a: dict) -> str:
        method, wanted = a["method"], a["pullNumber"]
        url, page = f"repos/{a['owner']}/{a['repo']}/pulls/{wanted}", f"?page={a.get('page', 1)}&per_page={a.get('perPage', 30)}"
        fail = {
            "get_diff": Failure("failed to get pull request diff", "GET", url),
            "get_files": Failure("failed to get pull request files", "GET", f"{url}/files{page}"),
            "get_reviews": Failure("failed to get pull request reviews", "GET", f"{url}/reviews{page}"),
            "get_commits": Failure("failed to get pull request commits", "GET", f"{url}/commits{page}"),
            "get_review_comments": Failure("failed to get pull request review threads"),
            "get_comments": Failure("failed to get issue comments", "GET", f"repos/{a['owner']}/{a['repo']}/issues/{wanted}/comments{page}"),
        }.get(method, Failure("failed to get pull request", "GET", url))
        if method == "get_comments":
            return self.issue_read(a | {"issue_number": wanted})
        repo, issue = self.pull_request(a, fail)
        head = self.ends(repo, issue)[1]
        if method == "get":
            return dumped(self.small_pull(repo, issue, alone=True))
        if method == "get_diff":
            return "".join(self.git_diff(change) for change in self.pull_changes(repo, issue))
        if method == "get_files":
            return dumped([self.small_file(change, True, renamed=True) for change in self.paged(self.pull_changes(repo, issue), a)])
        if method == "get_commits":
            found = self.paged(self.pull_commits(repo, issue), a)
            records = {sha: self.commits[sha].record for sha in found}
            return dumped(
                [{"sha": sha, "html_url": f"{SITE}{self.full(repo)}/commit/{sha}", "message": content(record["message"]), "author": self.signed(record)[0]} for sha, record in records.items()]
            )
        if method == "get_reviews":
            reviews = sorted(issue["pull"].get("reviews", []), key=lambda review: (review["state"] == "PENDING", review["at"], review["id"]))
            return dumped(
                [
                    kept(
                        "id state html_url",
                        id=review["id"],
                        state=review["state"],
                        body=content(review.get("body", "")),
                        html_url=f"{self.address(repo, issue)}#pullrequestreview-{review['id']}",
                        user=self.small_user(review["user"]),
                        commit_id=self.by_id[review["commit"]].sha,
                        submitted_at=None if review["state"] == "PENDING" else review["at"],
                        author_association=self.association(repo, review["user"]),
                    )
                    for review in self.paged(reviews, a)
                ]
            )
        if method == "get_review_comments":
            threads = sorted(issue["pull"].get("threads", []), key=lambda thread: (thread["comments"][0]["at"], thread["id"]))
            found, info = self.cursored(threads, a, lambda thread: thread["id"], a.get("perPage", 30), fail)
            return dumped({"review_threads": [self.small_thread(repo, issue, thread) for thread in found], "totalCount": len(threads), "pageInfo": info})
        record = self.commits[head].record
        if method == "get_status":
            statuses = record.get("statuses", [])
            states = {status["state"] for status in statuses}
            state = "failure" if states & {"error", "failure"} else "success" if states == {"success"} else "pending"
            return dumped(
                {
                    "state": state,
                    "sha": head,
                    "total_count": len(statuses),
                    "statuses": [
                        kept(
                            "state context",
                            state=status["state"],
                            context=status["context"],
                            description=status.get("description"),
                            target_url=status.get("url"),
                            created_at=status["at"],
                            updated_at=status["at"],
                        )
                        for status in statuses[:30]
                    ],
                }
            )
        runs = record.get("check_runs", [])
        return dumped(
            {
                "total_count": len(runs),
                "check_runs": [
                    kept(
                        "id name status",
                        id=run["id"],
                        name=run["name"],
                        status=run["status"],
                        conclusion=run.get("conclusion"),
                        html_url=f"{SITE}{self.full(repo)}/runs/{run['id']}",
                        details_url=run.get("url"),
                        started_at=run.get("started"),
                        completed_at=run.get("completed"),
                    )
                    for run in self.paged(runs, a)
                ],
            }
        )

    @staticmethod
    def git_diff(change: Change) -> str:
        """A file's part of a diff, as git diff writes it."""
        old, new = blob(change.old), blob(change.new)
        out = [f"diff --git a/{change.previous or change.path} b/{change.path}"]
        if change.previous:
            return "\n".join([*out, "similarity index 100%", f"rename from {change.previous}", f"rename to {change.path}", ""])
        added, removed = change.status == "added", change.status == "removed"
        out += ["new file mode 100644"] if added else ["deleted file mode 100644"] if removed else []
        out.append(f"index {'0' * 7 if added else old[:7]}..{'0' * 7 if removed else new[:7]}" + ("" if added or removed else " 100644"))
        names = "/dev/null" if added else f"a/{change.path}", "/dev/null" if removed else f"b/{change.path}"
        *_, diff = patch(change.old, change.new)
        if diff is None:
            out.append(f"Binary files {names[0]} and {names[1]} differ")
        elif diff:
            out += [f"--- {names[0]}", f"+++ {names[1]}", diff]
        return "\n".join([*out, ""])

    def small_thread(self, repo: dict, issue: dict, thread: dict) -> dict:
        lines_now = {key: self.line_now(repo, issue, thread, key) for key in ("line", "start_line") if key in thread}
        outdated = None in lines_now.values()
        comments = [
            kept(
                "path html_url",
                body=content(comment["body"]),
                path=thread["path"],
                line=None if outdated else lines_now.get("line"),
                original_line=thread.get("line"),
                start_line=None if outdated else lines_now.get("start_line"),
                original_start_line=thread.get("start_line"),
                author=comment["user"],
                created_at=comment["at"],
                updated_at=comment.get("updated", comment["at"]),
                html_url=f"{self.address(repo, issue)}#discussion_r{comment['id']}",
            )
            for comment in thread["comments"]
        ]
        resolved = thread.get("resolved", False)
        return {"id": self.node("PRRT", thread), "is_resolved": resolved, "is_outdated": outdated, "is_collapsed": resolved or outdated, "comments": comments[:100], "total_count": len(comments)}

    def list_pull_requests(self, a: dict) -> str:
        repo = self.repository(a, Failure("failed to list pull requests", "GET", f"repos/{a['owner']}/{a['repo']}/pulls"))
        state, head, sort = a.get("state", "open"), a.get("head", ""), a.get("sort", "created")
        found = [
            issue for issue in repo.get("issues", []) if "pull" in issue and state in ("all", issue.get("state", "open")) and (not a.get("base") or issue["pull"]["base"] == a["base"])
            # GitHub reads a head only with its owner, and gives every pull request without one.
            and (":" not in head or (lambda owner, _, branch: owner.lower() == self.head_repository(repo, issue)["owner"].lower() and branch == issue["pull"]["head"])(*head.partition(":")))
        ]
        if sort == "long-running":
            month = (when(self.now) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
            found = [issue for issue in found if issue["at"] <= month <= self.updated(issue)]
        key = {"updated": self.updated, "popularity": lambda issue: len(issue.get("comments", []))}.get(sort, lambda issue: issue["at"])
        # Sorted by when they were made, the newest come first; by anything else, that is so only when asked.
        found.sort(key=lambda issue: (key(issue), issue["number"]), reverse=a.get("direction", "desc" if sort == "created" else "asc") == "desc")
        return dumped(chosen([self.small_pull(repo, issue, alone=False) for issue in self.paged(found, a)], a.get("fields")))

    def reviewers_for(self, repo: dict, issue: dict, names: list[str], fail: Failure) -> None:
        """Asks people, and teams given as org/team, for a review."""
        pull = issue["pull"]
        for name in names:
            owner, slash, team = name.partition("/")
            if slash and owner and team and "/" not in team:
                if owner.lower() != repo["owner"].lower() or team.lower() not in self.teams(repo):
                    raise fail(422, f"Reviews may only be requested from collaborators. One or more of the teams you specified is not a collaborator of the {self.full(repo)} repository.")
                if team.lower() not in pull.get("team_reviewers", []):
                    pull.setdefault("team_reviewers", []).append(team.lower())
                continue
            user = self.users.get(name.lower())
            if user and user["login"] == issue["user"]:
                raise fail(422, "Review cannot be requested from pull request author.")
            if user is None or not self.belongs(repo, user["login"]):
                raise fail(422, f"Reviews may only be requested from collaborators. One or more of the users or teams you specified is not a collaborator of the {self.full(repo)} repository.")
            if user["login"] not in pull.get("reviewers", []):
                pull.setdefault("reviewers", []).append(user["login"])

    def comparable(self, repo: dict, head_repo: dict, head: str, base: str, fail: Failure, own: dict | None = None) -> None:
        """Refuses a pull request between two branches that cannot have one."""
        name = f"{head_repo['owner']}:{head}"
        if any(
            issue is not own
            and "pull" in issue
            and issue.get("state") != "closed"
            and self.head_repository(repo, issue) is head_repo
            and (issue["pull"]["head"], issue["pull"]["base"]) == (head, base)
            for issue in repo.get("issues", [])
        ):
            raise fail.invalid("PullRequest", "custom", f"A pull request already exists for {name}.")
        old, new = self.tip(repo, base), self.tip(head_repo, head)
        if self.start(old, new) is None:
            raise fail.invalid("PullRequest", "custom", f"The {head} branch has no history in common with {base}")
        if new in self.ancestors(old):
            raise fail.invalid("PullRequest", "custom", f"No commits between {base} and {head if head_repo is repo else name}")

    def create_pull_request(self, a: dict) -> str:
        fail = Failure("failed to create pull request", "POST", f"repos/{a['owner']}/{a['repo']}/pulls")
        repo = self.repository(a, fail, changes=True)
        owner, colon, head = a["head"].rpartition(":")
        head_repo = repo
        if colon and owner.lower() != repo["owner"].lower():
            head_repo = next((other for other in self.visible() if other["owner"].lower() == owner.lower() and self.network(other) == self.network(repo)), None)
        if head_repo is None or head not in head_repo["branches"]:
            raise fail.invalid("PullRequest.head")
        if a["base"] not in repo["branches"]:
            raise fail.invalid("PullRequest.base")
        if self.role(head_repo) < WRITE:
            raise fail(403, f"You need the write role in {self.full(head_repo)}, or a higher one, for this.")
        self.writes(fail, "PullRequest", a["title"], a.get("body"))
        self.comparable(repo, head_repo, head, a["base"], fail)
        pull = {"head": head, "base": a["base"]} | ({"head_repository": self.full(head_repo)} if head_repo is not repo else {}) | ({"draft": True} if a.get("draft") else {})
        pull |= {"maintainer_can_modify": True} if a.get("maintainer_can_modify") and head_repo is not repo else {}
        issue = {"id": self.new_id(), "number": self.next_number(repo), "title": a["title"], "body": a.get("body", ""), "user": self.state["user"], "at": self.now, "pull": pull}
        repo.setdefault("issues", []).append(issue)
        self.issues[issue["id"]] = repo, issue
        self.ask_reviewers(repo, issue, a.get("reviewers", []), keeps=True)
        return dumped({"id": str(issue["id"]), "url": self.address(repo, issue)})

    def ask_reviewers(self, repo: dict, issue: dict, names: list[str], keeps: bool) -> None:
        """Asks for reviews in a request of its own: all of ``names``, or none, what was done before staying if it ``keeps``."""
        if not names:
            return
        fail = Failure("failed to request reviewers", "POST", f"repos/{self.full(repo)}/pulls/{issue['number']}/requested_reviewers", keeps)
        before = {key: [*issue["pull"].get(key, [])] for key in ("reviewers", "team_reviewers")}
        try:
            if self.role(repo) < TRIAGE:
                raise fail(403, f"You need the triage role in {self.full(repo)}, or a higher one, for this.")
            self.reviewers_for(repo, issue, names, fail)
        except ToolError:
            issue["pull"] |= before
            raise
        if any(issue["pull"].get(key, []) != old for key, old in before.items()):
            issue["updated"] = self.now

    def update_pull_request(self, a: dict) -> str:
        given = [key for key in ("title", "body", "state", "base", "maintainer_can_modify") if key in a]
        if not given and "draft" not in a and not a.get("reviewers"):
            raise ToolError("No update parameters provided.")
        fail = Failure("failed to update pull request", "PATCH", f"repos/{a['owner']}/{a['repo']}/pulls/{a['pullNumber']}")
        repo, issue = self.pull_request(a, fail, changes=True)
        pull, mine, before = issue["pull"], issue["user"] == self.state["user"], json.dumps(issue)
        head_repo = self.head_repository(repo, issue)
        if given and not mine and self.role(repo) < (TRIAGE if given == ["state"] else WRITE):
            raise fail(403, "Must have admin rights to Repository.")
        if given:
            self.writes(fail, "PullRequest", a.get("title"), a.get("body"))
            state, closed, base = a.get("state", issue.get("state", "open")), issue.get("state") == "closed", a.get("base", pull["base"])
            if base != pull["base"]:
                if closed and state == "closed":
                    raise fail.invalid("PullRequest.base", "custom", "Cannot change the base branch of a closed pull request.")
                if base not in repo["branches"]:
                    raise fail.invalid("PullRequest.base")
            if closed and state == "open":
                self.reopenable(repo, issue, fail)
                if "merged_by" in pull:
                    raise fail.invalid("PullRequest.state", "custom", "state cannot be changed. The pull request cannot be reopened.")
                if pull["head"] not in head_repo["branches"] or base not in repo["branches"]:
                    raise fail.invalid("PullRequest.state", "custom", f"state cannot be changed. The {pull['head']} branch or the {base} branch has been deleted.")
            if state == "open" and (closed or base != pull["base"]):
                self.comparable(repo, head_repo, pull["head"], base, fail, issue)
            issue |= {key: a[key] for key in ("title", "body") if key in a}
            if state == "closed" and not closed:
                self.close(repo, issue)
            elif closed and state == "open":
                for thing, key in ((pull, "head_commit"), (pull, "base_commit"), (issue, "closed_at"), (issue, "closed_by")):
                    del thing[key]
                issue["state"] = "open"
            pull["base"] = base
            if "maintainer_can_modify" in a and head_repo is not repo:
                pull["maintainer_can_modify"] = a["maintainer_can_modify"]
            if json.dumps(issue) != before:
                issue["updated"] = self.now
        if "draft" in a and a["draft"] != pull.get("draft", False):
            fail = Failure("Failed to convert pull request to draft" if a["draft"] else "Failed to mark pull request ready for review", keeps=json.dumps(issue) != before)
            if not mine and self.role(repo) < WRITE:
                raise fail(403, f"{self.state['user']} does not have the correct permissions to change this pull request")
            if issue.get("state") == "closed":
                raise fail(422, "The pull request is closed.")
            pull["draft"] = a["draft"]
            issue["updated"] = self.now
        if a.get("reviewers") and issue.get("state") == "closed":
            raise Failure("failed to request reviewers", "POST", f"repos/{a['owner']}/{a['repo']}/pulls/{a['pullNumber']}/requested_reviewers", json.dumps(issue) != before)(
                422, "Reviews cannot be requested on a closed pull request."
            )
        self.ask_reviewers(repo, issue, a.get("reviewers", []), keeps=json.dumps(issue) != before)
        return dumped({"id": str(issue["id"]), "url": self.address(repo, issue)})

    def merge_pull_request(self, a: dict) -> str:
        fail = Failure("failed to merge pull request", "PUT", f"repos/{a['owner']}/{a['repo']}/pulls/{a['pullNumber']}/merge")
        repo, issue = self.pull_request(a, fail, WRITE)
        state, reason = self.mergeable(repo, issue)
        # What only the branch's protection blocks, those it does not hold for can merge.
        if reason and (state != "blocked" or self.protection(repo, issue["pull"]["base"])):
            raise fail(405, reason)
        pull, method, wanted = issue["pull"], a.get("merge_method", "merge"), issue["number"]
        base, head = self.ends(repo, issue)
        if a.get("expectedHeadSha") and a["expectedHeadSha"].lower() != head:
            raise fail(409, "Head branch was modified. Review and try the merge again.")
        if "\0" in a.get("commit_title", "") + a.get("commit_message", ""):
            raise fail(422, "The commit message has a NUL.")
        commits = self.pull_commits(repo, issue)
        tree = merged(*(self.commits[sha].tree for sha in (self.start(base, head), base, head)))
        messages = [self.commits[sha].record["message"] for sha in commits]
        if method == "merge":
            title = a.get("commit_title") or f"Merge pull request #{wanted} from {self.head_repository(repo, issue)['owner']}/{pull['head']}"
            sha = self.commit(tree, [base, head], f"{title}\n\n{a.get('commit_message') or issue['title']}")
        elif method == "squash":
            first, _, rest = messages[0].partition("\n") if len(commits) == 1 else (issue["title"], "", "\n\n".join(f"* {message}" for message in messages))
            body = a.get("commit_message") or rest.strip("\n")
            sha = self.commit(tree, [base], (a.get("commit_title") or f"{first} (#{wanted})") + (f"\n\n{body}" if body else ""), author=issue["user"], committer=self.state["user"])
        else:
            sha = base
            for one in commits:
                commit = self.commits[one]
                if len(commit.parents) > 1:
                    continue
                before = self.commits[commit.parents[0]].tree if commit.parents else {}
                if (tree := merged(before, self.commits[sha].tree, commit.tree)) is None:
                    raise fail(405, "This branch can't be rebased")
                if tree != self.commits[sha].tree:
                    sha = self.commit(tree, [sha], commit.record["message"], author=commit.record["author"], at=commit.record["at"], committer=self.state["user"], committed=self.now)
            if sha == base:
                raise fail(405, "This branch can't be rebased")
        self.move(repo, pull["base"], sha, issue)
        return dumped({"sha": sha, "merged": True, "message": "Pull Request successfully merged"})

    # ------------------------------------------------------------------------------------------------
    # The tools: reviews.

    def pending(self, issue: dict) -> dict | None:
        return next((review for review in issue["pull"].get("reviews", []) if review["state"] == "PENDING"), None)

    def submit(self, repo: dict, issue: dict, review: dict, event: str, body: str, fail: Failure) -> None:
        """Submits a review, made or pending. The account is then no longer asked for one, nor are its teams."""
        told = any(comment.get("review") == review["id"] for thread in issue["pull"].get("threads", []) for comment in thread["comments"])
        if issue["user"] == self.state["user"] and event != "COMMENT":
            raise fail(422, f"Review Can not {'approve' if event == 'APPROVE' else 'request changes on'} your own pull request")
        if event == "REQUEST_CHANGES" and not body.strip() or event == "COMMENT" and not body.strip() and not told:
            raise fail(422, "Body can't be blank")
        if len(body) > 65536:
            raise fail(422, "Body is too long (maximum is 65536 characters)")
        review |= {"state": VERDICTS[event], "at": self.now} | ({"body": body} if body else {})
        teams = self.teams(repo)
        for key, mine in (("reviewers", lambda login: login == self.state["user"]), ("team_reviewers", lambda team: self.state["user"] in teams[team])):
            if key in issue["pull"]:
                issue["pull"][key] = [name for name in issue["pull"][key] if not mine(name)]

    def pull_request_review_write(self, a: dict) -> str:
        method, event, body = a["method"], a.get("event"), a.get("body", "")
        if method in ("resolve_thread", "unresolve_thread"):
            return self.resolve(a, method == "resolve_thread")
        repo, issue = self.pull_request(a, Failure("failed to get pull request" if method == "create" else "failed to get pending pull request reviews"), changes=True)
        pull, pending, head = issue["pull"], self.pending(issue), self.ends(repo, issue)[1]
        self.unlocked(repo, issue, Failure("failed to submit pull request review"))
        if method == "create":
            if pending:
                raise ToolError("User can only have one pending review per pull request")
            at = self.resolved(repo, a["commitID"]) if a.get("commitID") else head
            if at not in self.pull_commits(repo, issue):
                raise ToolError(f"Could not resolve to a commit of this pull request with the OID '{a['commitID']}'.")
            if not event and body:
                raise ToolError("body goes with event: a pending review gets its body when it is submitted, with submit_pending")
            review = {"id": self.new_id(), "user": self.state["user"], "state": "PENDING", "at": self.now, "commit": self.commits[at].record["id"]}
            if event:
                self.submit(repo, issue, review, event, body, Failure("failed to submit pull request review"))
            pull.setdefault("reviews", []).append(review)
            return "pull request review submitted successfully" if event else "pending pull request created"
        if pending is None:
            raise ToolError("No pending review found for the viewer")
        if method == "submit_pending":
            if not event:
                raise ToolError(
                    'failed to submit pull request review: Variable $input of type SubmitPullRequestReviewInput! was provided invalid value for event (Expected "" to be one of: COMMENT, APPROVE, REQUEST_CHANGES, DISMISS)'
                )
            self.submit(repo, issue, pending, event, body, Failure("failed to submit pull request review"))
            for thread in pull.get("threads", []):
                for comment in thread["comments"]:
                    if comment.get("review") == pending["id"]:
                        comment["at"] = self.now
            return "pending pull request review successfully submitted"
        pull["reviews"].remove(pending)
        for thread in pull.get("threads", []):
            thread["comments"] = [comment for comment in thread["comments"] if comment.get("review") != pending["id"]]
        pull["threads"] = [thread for thread in pull.get("threads", []) if thread["comments"]]
        return "pending pull request review successfully deleted"

    def resolve(self, a: dict, resolved: bool) -> str:
        """Resolves a thread, or not; the repository and the number are not used."""
        verb = "resolve" if resolved else "unresolve"
        if not a.get("threadId"):
            raise ToolError("threadId is required for resolve_thread and unresolve_thread methods")
        fail = Failure(f"failed to {verb} review thread")
        for repo, issue in self.issues.values():
            for thread in issue.get("pull", {}).get("threads", []):
                if self.node("PRRT", thread) == a["threadId"] and self.role(repo):
                    if self.role(repo) < WRITE and issue["user"] != self.state["user"] or repo.get("archived", False):
                        raise fail(403, f"{self.state['user']} does not have the correct permissions to {verb} this thread")
                    if thread.get("resolved", False) != resolved:
                        thread["resolved"] = resolved
                    return f"review thread {verb}d successfully"
        raise ToolError(f"{fail.what}: Could not resolve to a node with the global id of '{a['threadId']}'")

    def add_comment_to_pending_review(self, a: dict) -> str:
        repo, issue = self.pull_request(a, Failure("failed to get pending pull request reviews"), changes=True)
        if (pending := self.pending(issue)) is None:
            raise ToolError("No pending review found for the viewer")
        self.said(a["body"], "PullRequestReviewComment", Failure("failed to add comment to pending review", "POST", "graphql"))
        base = self.start(self.ends(repo, issue)[0], self.by_id[pending["commit"]].sha)
        thread = {"id": self.new_id(), "path": a["path"].removeprefix("/"), "commit": pending["commit"], "base": self.commits[base].record["id"]}
        lined = {key: a[given] for given, key in (("line", "line"), ("startLine", "start_line")) if a.get(given)} | {
            key: a[given] for given, key in (("side", "side"), ("startSide", "start_side")) if a.get(given)
        }
        if a["subjectType"] == "LINE" and "line" not in lined or a["subjectType"] == "FILE" and lined:
            raise ToolError("line is needed for the subjectType LINE, and line, side, startLine and startSide are not taken for FILE")
        thread |= lined
        if not self.shown(thread):
            raise ToolError(
                "Failed to add comment to pending review. Possible reasons:\n- The line number doesn't exist in the pull request diff\n- The file path is incorrect\n- The side (LEFT/RIGHT) is invalid for the specified line\n"
            )
        thread["comments"] = [{"id": self.new_id(), "user": self.state["user"], "at": self.now, "body": a["body"], "review": pending["id"]}]
        issue["pull"].setdefault("threads", []).append(thread)
        return "pull request review comment successfully added to pending review"

    def add_reply_to_pull_request_comment(self, a: dict) -> str:
        body, emoji, about = a.get("body"), a.get("reaction"), a["commentId"]
        if body is None and emoji is None:
            raise ToolError("at least one of body or reaction is required")
        if body == "":
            raise ToolError("body cannot be empty when provided")
        if body is not None and not a.get("pullNumber"):
            raise ToolError("missing required parameter: pullNumber")
        url = f"repos/{a['owner']}/{a['repo']}/pulls"

        def found(fail: Failure, reacts: bool = False) -> tuple[dict, dict, dict]:
            repo = self.repository(a, fail, changes=True)
            for issue in repo.get("issues", []):
                for thread in issue.get("pull", {}).get("threads", []):
                    for comment in thread["comments"]:
                        if comment["id"] == about and comment.get("review") != (self.pending(issue) or {"id": 0})["id"]:
                            self.unlocked(repo, issue, fail, reacts)
                            return issue, thread, comment
            raise fail(404, "Not Found")

        reaction = comment = None
        if emoji:
            _, _, thing = found(Failure("failed to add reaction to pull request review comment", "POST", f"{url}/comments/{about}/reactions"), reacts=True)
            known = len(thing.get("reactions", []))
            made = self.react(thing, emoji)
            keeps = len(thing["reactions"]) > known
            reaction = {"id": str(made), "url": f"{API}{url}/comments/{about}/reactions/{made}"}
        if body is not None:
            fail = Failure("failed to add reply to pull request comment", "POST", f"{url}/{a['pullNumber']}/comments", keeps=reaction is not None and keeps)
            issue, thread, above = found(fail)
            if issue["number"] != a["pullNumber"]:
                raise fail(404, "Not Found")
            if above is not thread["comments"][0]:
                raise fail(422, "commentId must be the first comment of its thread: replies to replies are not supported")
            self.said(body, "PullRequestReviewComment", fail)
            thread["comments"].append(new := {"id": self.new_id(), "user": self.state["user"], "at": self.now, "body": body})
            comment = {"id": str(new["id"]), "url": f"{SITE}{self.full(self.repositories[f'{a["owner"]}/{a["repo"]}'.lower()])}/pull/{issue['number']}#discussion_r{new['id']}"}
        return dumped({"comment": comment, "reaction": reaction} if comment and reaction else comment or reaction)
