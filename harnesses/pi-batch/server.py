"""An MCP server with one tool, read_folder: every text file under a folder in one answer. Standard library only.

With the argument `clean` (pi-cleaner) the answer is cleaned first, without losing anything a file says:
emails go through input-cleaner's email_thread profile, which drops address headers and signatures, and a
paragraph that is identical in several places is written once and referred to by a label afterwards.
With the argument `raw` (pi-batch, the control) the files are returned exactly as they are."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

CLEAN = sys.argv[1:] == ["clean"]
if CLEAN:
    from inputcleaner.pipeline import clean

MIN_REPEATS, MIN_CHARS = 3, 60  # a paragraph worth a label: seen three times and longer than the label costs


def files(folder):
    for path in sorted(Path(folder).rglob("*")):
        if path.is_file() and not any(part.startswith(".") for part in path.relative_to(folder).parts):
            try:
                yield str(path.relative_to(folder)), path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                yield str(path.relative_to(folder)), "(not a text file)"


def shortened(named):
    """(the repeated paragraphs, each with its label; the files with those paragraphs replaced by the label)."""
    texts = [(name, clean(text, "email_thread").text if text.startswith("From: ") else text) for name, text in named]
    split = [(name, re.split(r"\n\s*\n", text.strip("\n"))) for name, text in texts]
    seen = Counter(block for _, blocks in split for block in blocks)
    labels = {}
    for block, count in seen.items():
        if count >= MIN_REPEATS and len(block) >= MIN_CHARS:
            labels[block] = f"[repeat {len(labels) + 1}]"
    out = [(name, "\n\n".join(labels.get(block, block) for block in blocks)) for name, blocks in split]
    return [f"{label}\n{block}" for block, label in labels.items()], out


def read_folder(folder):
    if not Path(folder).is_dir():
        raise ValueError(f"not a folder: {folder}")
    named = list(files(folder))
    parts = []
    if CLEAN:
        repeats, named = shortened(named)
        if repeats:
            parts.append("Paragraphs that appear several times are written once here. Wherever a file shows a label, read the whole paragraph in its place.\n\n" + "\n\n".join(repeats))
    parts += [f"===== {name} =====\n{text.rstrip()}" for name, text in named]
    return "\n\n".join(parts) or "(no files)"


TOOL = {
    "name": "read_folder",
    "description": "Read every file under a folder at once. Give the folder's absolute path. Use it instead of opening files one by one.",
    "inputSchema": {"type": "object", "properties": {"folder": {"type": "string"}}, "required": ["folder"]},
}


def answer(request):
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "folder", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "read_folder":
        try:
            text, failed = read_folder(str(params.get("arguments", {}).get("folder", ""))), False
        except (OSError, ValueError) as error:
            text, failed = f"error: {error}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


if __name__ == "__main__":
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        try:
            reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
        except LookupError as error:
            reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
        print(json.dumps(reply), flush=True)
