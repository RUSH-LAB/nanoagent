"""Whether Linux users can read, write, list, create in or delete paths, worked out as the skill states it from a
case's saved ls -l, getfacl, passwd, group and id output, written as the skill's answer lines; and the check of a
run's answer against them."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

CASES = Path(__file__).resolve().parent.parent / "use-cases"
ACTIONS = ["read", "write", "list", "create", "delete"]
NEEDS = {"read": "r", "write": "w", "list": "rx", "create": "wx", "delete": "wx"}
LS = re.compile(r"^([dl\-bcps])([rwxsStT\-]{9})([+.@]?)\s+\d+\s+(\S+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s+\S+\s+(.+)$")
ID = re.compile(r"^uid=(\d+)\((\S+?)\) gid=(\d+)\((\S+?)\) groups=(\S+)$")
ENTRY = re.compile(r"^(default:)?(user|group|mask|other):([^:]*):([r\-][w\-][x\-])\s*(#effective:[r\-][w\-][x\-])?$")


@dataclass
class Item:
    """One path as the listings show it."""

    kind: str  # d or -
    owner: str
    group: str
    letters: str  # the nine permission letters
    acl: bool
    entries: dict = field(default_factory=dict)  # from getfacl: {("user", ""): "rw-", ("user", "omar"): "rw-", ...}

    @property
    def sticky(self):
        return self.letters[8] in "tT"

    def bits(self, position):
        """The rwx letters of the owner (0), group (1) or other (2) class, with s, S, t and T read as x or not."""
        part = self.letters[3 * position:3 * position + 3]
        return part[:2] + ("x" if part[2] in "xst" else "-")


@dataclass
class System:
    items: dict[str, Item] = field(default_factory=dict)
    uids: dict[str, int] = field(default_factory=dict)
    primary: dict[str, int] = field(default_factory=dict)
    gids: dict[int, str] = field(default_factory=dict)
    members: dict[str, set[str]] = field(default_factory=dict)
    ids: dict[str, set[str]] = field(default_factory=dict)  # from id lines

    def groups(self, user):
        if user in self.ids:
            return self.ids[user]
        if user not in self.primary:
            raise ValueError(f"{user} is in no passwd line and no id line")
        primary = {self.gids[self.primary[user]]}
        return primary | {name for name, users in self.members.items() if user in users}

    def uid(self, user):
        if user in self.uids:
            return self.uids[user]
        raise ValueError(f"{user} has no uid")


def normal(path):
    return str(PurePosixPath("/" + path.strip("/")))


def add(items, path, item):
    """Record a listing of ``path``; two listings of it must agree."""
    if path in items and (items[path].kind, items[path].owner, items[path].group, items[path].letters, items[path].acl) != (item.kind, item.owner, item.group, item.letters, item.acl):
        raise ValueError(f"two listings of {path} disagree")
    if path in items:
        item.entries = items[path].entries
    items[path] = item


def read_system(case):
    """Everything the case's files say: every ls line, getfacl block, passwd, group and id line, in any of its files."""
    system = System()
    acls = {}
    files = json.loads((CASES / f"{case}.json").read_text(encoding="utf-8"))["files"]
    for stored in files.values():
        file = CASES.parent / stored
        base, facl = None, None
        for raw in file.read_text(encoding="utf-8").splitlines():
            line = raw.rstrip()
            command = re.match(r"^(?:\S+[$#]|\$) (.*)$", line)
            if command:
                words = command.group(1).split()
                base = None
                if words and words[0] == "ls" and not any(word.startswith("-") and "d" in word for word in words[1:]):
                    targets = [word for word in words[1:] if not word.startswith("-")]
                    if len(targets) != 1:
                        raise ValueError(f"{file.name}: ls of {len(targets)} folders' contents: {line}")
                    base = normal(targets[0])
                facl = None
                continue
            if match := LS.match(line):
                kind, letters, mark, owner, group, name = match.groups()
                item = Item(kind, owner, group, letters, mark == "+")
                if base is not None:
                    path = str(PurePosixPath(base).parent) if name == ".." else normal(f"{base}/{name}")
                else:
                    path = normal(name)
                add(system.items, path, item)
                continue
            if line.startswith("# file: "):
                facl = normal(line[len("# file: "):])
                acls[facl] = {}
                continue
            if facl is not None and line.startswith("# "):
                continue
            if facl is not None and (entry := ENTRY.match(line)):
                if not entry.group(1):
                    acls[facl][(entry.group(2), entry.group(3))] = entry.group(4)
                continue
            if facl is not None and not line:
                facl = None
                continue
            if match := ID.match(line):
                uid, user, gid, group, groups = match.groups()
                system.uids[user], system.primary[user], system.gids[int(gid)] = int(uid), int(gid), group
                system.ids[user] = set(re.findall(r"\d+\((\S+?)\)", groups))
                continue
            fields = line.split(":")
            if len(fields) == 7 and fields[2].isdigit() and fields[3].isdigit():
                system.uids[fields[0]], system.primary[fields[0]] = int(fields[2]), int(fields[3])
            elif len(fields) == 4 and fields[2].isdigit():
                system.gids[int(fields[2])] = fields[0]
                system.members[fields[0]] = {name for name in fields[3].split(",") if name}
    for path, entries in acls.items():
        if path not in system.items:
            raise ValueError(f"getfacl of {path}, which no listing shows")
        system.items[path].entries = entries
    for path, item in system.items.items():
        if item.acl and not item.entries:
            raise ValueError(f"{path} has an ACL but no getfacl output")
    return system


def has(item, user, groups, needed):
    """Whether ``user``, in ``groups``, has every permission in ``needed`` on ``item``, as the skill's four steps say."""
    def holds(letters):
        return all(letter in letters for letter in needed)

    if item.entries:
        entries, mask = item.entries, item.entries.get(("mask", ""), "rwx")
    else:
        entries, mask = {("user", ""): item.bits(0), ("group", ""): item.bits(1), ("other", ""): item.bits(2)}, "rwx"

    def masked(letters):
        return "".join(letter if letter in mask else "-" for letter in letters)

    if user == item.owner:
        return holds(entries[("user", "")])
    if ("user", user) in entries:
        return holds(masked(entries[("user", user)]))
    matching = [letters for (kind, name), letters in entries.items() if kind == "group" and (name or item.group) in groups]
    if matching:
        return any(holds(masked(letters)) for letters in matching)
    return holds(entries[("other", "")])


def decide(system, user, action, path):
    """The answer for one user, action and path: allowed, or where and why it is denied."""
    path = normal(path)
    if system.uid(user) == 0:
        return "allowed"
    groups = system.groups(user)
    target = PurePosixPath(path)
    folders = [str(parent) for parent in reversed(target.parents)]
    for folder in folders:
        item = lookup(system, folder)
        if item.kind != "d":
            raise ValueError(f"{folder} is on the way to {path} but is not a directory")
        if not has(item, user, groups, "x"):
            return f"denied at {folder}, needs x"
    if action == "delete":
        folder = folders[-1]
        if not has(lookup(system, folder), user, groups, "wx"):
            return f"denied at {folder}, needs wx"
        parent = lookup(system, folder)
        if parent.sticky and user not in (lookup(system, path).owner, parent.owner):
            return f"denied at {folder}, sticky"
        return "allowed"
    item = lookup(system, path)
    if (item.kind == "d") != (action in ("list", "create")):
        raise ValueError(f"{action} of {path}, which is {'a directory' if item.kind == 'd' else 'a file'}")
    return "allowed" if has(item, user, groups, NEEDS[action]) else f"denied at {path}, needs {NEEDS[action]}"


def lookup(system, path):
    if path not in system.items:
        raise ValueError(f"no listing shows {path}")
    return system.items[path]


def expected(case, questions):
    """The answer's lines for the questions, each (login name, action, path), from the case's files."""
    system = read_system(case)
    resolved = []
    for user, action, pattern in questions:
        if action not in ACTIONS:
            raise ValueError(f"unknown action {action}")
        paths = [path for path in system.items if PurePosixPath(path).match(pattern)]
        if len(paths) != 1:
            raise ValueError(f"case {case}: expected one path matching {pattern!r}, got {paths}")
        resolved.append((user, action, paths[0]))
    ordered = sorted(resolved, key=lambda question: (question[0], question[2], ACTIONS.index(question[1])))
    return [f"{user} {action} {path}: {decide(system, user, action, path)}" for user, action, path in ordered]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        line = got[index] if index < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every line matches"}
