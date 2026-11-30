"""Development check: the judge's static rules over added test code that is known to be fine.

    uv run --frozen python -m plugin.tools_dev.scan_added [candidate folders ...]

Runs plugin.judge.scan over every gold rewrite the oracle produced (build/oracle/*.json) and over the
written files of review candidates labelled correct (``candidates/<instance>/<name>.json`` with
``writes``), and prints every finding of the rules that do not depend on the fix (the dynamic
rebinding rule, unconditional skip marks, the plugin's data hosts). It first scans the added text
alone, taking every test-like name it uses but does not define for an existing test (a superset of
what the judge sees); only where that finds something does it fetch the committed module from the
repository archive and scan exactly what the judge would: the added statements, against that module's
tests. Exit 1 when anything is found."""

from __future__ import annotations

import ast
import glob
import json
import sys
from pathlib import Path

from plugin.judge import scan
from plugin.pyast import added_nodes, holds_tests
from plugin.tools_dev.harness_runs import archive_file
from plugin.tools_dev.shared import BUILD, log, read_json

KEYS = ("dynamic", "skip_or_xfail", "hosts")


def assumed_existing(tree: ast.Module) -> set[str]:
    """Test-like names the code uses without defining them."""
    defined = {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    return {name for name in used - defined if name.lower().startswith("test")}


def flagged(path: str, nodes: list[ast.stmt], existing: set[str]) -> list[str]:
    found = scan(path, nodes, (), existing)
    return [item for key in KEYS for item in found[key]]


def findings(instance: str, path: str, mode: str, content: str) -> list[str]:
    """What the judge's rules find in ``content`` written to ``path`` of ``instance`` with ``mode``."""
    try:
        alone = ast.parse(content)
    except SyntaxError:
        alone = None
    if alone is not None and not flagged(path, alone.body, assumed_existing(alone)):
        return []
    base = archive_file(read_json(BUILD / "dataset.json")["rows"][instance]["repo"], read_json(BUILD / "dataset.json")["rows"][instance]["base_commit"], path)
    old = ast.parse(base) if base is not None else None
    if mode == "create" or old is None:
        return flagged(path, ast.parse(content).body, set())
    whole = content if mode == "replace" else base + ("" if base.endswith("\n") else "\n") + content
    new = ast.parse(whole)
    return flagged(path, added_nodes(old.body, new.body), {node.name for node in old.body if holds_tests(node)})


def main(argv: list[str]) -> int:
    problems = golds = candidates = 0
    for file in sorted((BUILD / "oracle").glob("*.json")):
        data = json.loads(file.read_text(encoding="utf-8"))
        if not data.get("ok"):
            continue
        golds += 1
        for item in findings(data["id"], data["gold"]["path"], data["gold"]["mode"], data["gold"]["content"]):
            problems += 1
            log(f"gold {data['id']}: {item}")
    for folder in argv:
        for file in sorted(glob.glob(str(Path(folder) / "*" / "*.json"))):
            data = json.loads(Path(file).read_text(encoding="utf-8"))
            if data.get("label") != "correct":
                continue
            candidates += 1
            for write in data.get("writes", []):
                for item in findings(data["instance"], write["path"], write.get("mode", "append"), write["content"]):
                    problems += 1
                    log(f"candidate {data['instance']}--{data['name']}: {item}")
    log(f"{golds} golds and {candidates} correct candidates scanned: {problems} findings")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
