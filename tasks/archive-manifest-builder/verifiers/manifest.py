"""The shared solver and check of archive-manifest-builder: the submission's rules.build_manifest on a case's project."""

import csv
import io
from pathlib import Path

from contract import ArchiveManifestInput
from rules import build_manifest

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
HEADER = ["path", "size", "sha256"]


def expected(case: str, project: str) -> dict[str, str]:
    """{"manifest.csv": text}: the manifest of use-cases/files/<case>/<project> by its archive-rules."""
    includes, excludes = [], []
    for line in (FILES / case / project / "archive-rules").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        kind, pattern = line.split(maxsplit=1)
        {"include": includes, "exclude": excludes}[kind].append(pattern)
    entries = build_manifest(ArchiveManifestInput(project, includes, excludes), FILES / case)
    lines = [",".join(HEADER)] + [f"{entry.path},{entry.size},{entry.sha256}" for entry in entries]
    return {"manifest.csv": "\n".join(lines) + "\n"}


def rows(text: str) -> list[list[str]]:
    table = csv.reader(io.StringIO(text.removeprefix("﻿")))
    return [[cell.strip() for cell in row] for row in table if any(cell.strip() for cell in row)]


def check(run, expected_files: dict[str, str]) -> dict:
    path = Path(run) / "workspace/manifest.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no manifest.csv"}
    try:
        got = rows(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as error:
        return {"correct": False, "reason": f"manifest.csv is not UTF-8 text: {error}"}
    want = rows(expected_files["manifest.csv"])
    if not got or got[0] != HEADER:
        header = ",".join(got[0]) if got else None
        return {"correct": False, "reason": f"manifest.csv's header is {header!r}, not {','.join(HEADER)!r}"}
    for index, (got_row, want_row) in enumerate(zip(got[1:], want[1:]), start=1):
        if got_row != want_row:
            return {"correct": False, "reason": f"manifest.csv's row {index} is {','.join(got_row)!r}, not {','.join(want_row)!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"manifest.csv has {len(got) - 1} files, not {len(want) - 1}"}
    return {"correct": True, "reason": f"manifest.csv lists the {len(want) - 1} files the rules pick"}
