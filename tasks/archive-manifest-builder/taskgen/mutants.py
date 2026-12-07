"""Checks that every plausible mistake changes at least one case's manifest.

    cd tasks/archive-manifest-builder/verifiers && python3 ../taskgen/mutants.py
"""

import fnmatch
import hashlib
import re
from pathlib import PurePosixPath

import manifest
import rules

CASES = {n: next((manifest.FILES / n).iterdir()).name for n in ["001", "002", "003", "004", "005"]}


def parse(folder):
    inc, exc, order = [], [], []
    for line in (folder / "archive-rules").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            kind, pat = line.split(maxsplit=1)
            (inc if kind == "include" else exc).append(pat)
            order.append((kind, pat))
    return inc, exc, order


def files(folder, hidden=True):
    out = []
    for p in folder.rglob("*"):
        rel = p.relative_to(folder).as_posix()
        if p.is_file() and (hidden or not any(part.startswith(".") for part in rel.split("/"))):
            out.append(rel)
    return out


def solve(n, match=None, hidden=True, sort=sorted, digest=None, last_wins=False):
    folder = manifest.FILES / n / CASES[n]
    inc, exc, order = parse(folder)
    match = match or rules.path_matches
    picked = []
    for rel in files(folder, hidden):
        if last_wins:
            keep = not inc
            for kind, pat in order:
                if match(rel, pat):
                    keep = kind == "include"
        else:
            keep = (not inc or any(match(rel, p) for p in inc)) and not any(match(rel, p) for p in exc)
        if keep:
            picked.append(rel)
    data = digest or (lambda p: p.read_bytes())
    return [(rel, hashlib.sha256(data(folder / rel)).hexdigest()) for rel in sort(picked)]


def no_zero_dirs(path, pattern):
    return re.fullmatch(rules._glob_regex(pattern).pattern.replace("(?:.*/)?", ".*/"), path) is not None


def walk_order(paths):
    return sorted(paths, key=lambda p: p.split("/"))


MUTANTS = {
    "fnmatch: * crosses /": dict(match=lambda p, pat: fnmatch.fnmatchcase(p, pat)),
    "PurePath.match: anchored at the right": dict(match=lambda p, pat: PurePosixPath(p).match(pat)),
    "**/ needs a folder": dict(match=no_zero_dirs),
    "hidden files skipped": dict(hidden=False),
    "folder-walk order": dict(sort=walk_order),
    "case-insensitive order": dict(sort=lambda ps: sorted(ps, key=str.lower)),
    "hash of decoded text": dict(digest=lambda p: p.read_text(encoding="utf-8", errors="replace").encode()),
    "last matching line wins": dict(last_wins=True),
    "pattern matches the file name": dict(match=lambda p, pat: rules.path_matches(p, pat) or fnmatch.fnmatchcase(p.rsplit("/", 1)[-1], pat)),
}

right = {n: solve(n) for n in CASES}
for n, project in CASES.items():
    text = manifest.expected(n, project)["manifest.csv"]
    assert [tuple(r[::2]) for r in manifest.rows(text)[1:]] == right[n], n
bad = False
for name, kw in MUTANTS.items():
    changed = [n for n in CASES if solve(n, **kw) != right[n]]
    print(f"{name}: changes {changed or 'NOTHING'}")
    bad |= not changed
raise SystemExit(bad)
