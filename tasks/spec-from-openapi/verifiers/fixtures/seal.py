"""Writes each case's starting API session, use-cases/files/NNN/.api/session.bin, from the vendor's OpenAPI document
the case attaches (<vendor>-openapi.json) and fixtures/<vendor>.json beside this file: how the vendor's live service
answers each operation ("api") and the records it serves ("records"). Run it after changing either:

    python tasks/spec-from-openapi/verifiers/fixtures/seal.py

The verifiers never read these fixtures: they read each case's own session.bin and document."""

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parent.parent
TOOL = importlib.util.spec_from_file_location("vendor_api", TASK / "skill/write-a-source-spec/tools/api.py")
tool = importlib.util.module_from_spec(TOOL)
TOOL.loader.exec_module(tool)
SUFFIX = "-openapi.json"


def seal(case):
    files = json.loads((TASK / f"use-cases/{case}.json").read_text(encoding="utf-8"))["files"]
    [document] = [TASK / stored for name, stored in files.items() if name.endswith(SUFFIX)]
    vendor = json.loads((HERE / document.name.removesuffix(SUFFIX)).with_suffix(".json").read_text(encoding="utf-8"))
    spec = json.loads(document.read_text(encoding="utf-8"))
    declared = {f"{method.upper()} {path}" for path, methods in spec["paths"].items() for method in methods}
    if declared != set(vendor["api"]):
        raise ValueError(f"case {case}: the document declares {sorted(declared)}, the fixture serves {sorted(vendor['api'])}")
    session = {"document": spec, "api": vendor["api"], "records": vendor["records"], "calls": []}
    tool.save(session, document.parent / ".api/session.bin")


if __name__ == "__main__":
    for path in sorted((TASK / "use-cases").glob("*.json")):
        seal(path.stem)
