"""pi-recall's MCP server: one tool, recall, which returns the skill the agent is using, in full, and, when the user's
message is a near-duplicate of one answered correctly before, the verified program from library.json
(build_library.py) that answered it. Standard library only; MCP over stdio, JSON-RPC 2.0, one message per line.

    python3 recall_server.py library.json [--always]

The gate is locality-sensitive hashing: the library's messages are indexed by their MinHash signatures in BANDS bands
of ROWS rows, and a message finds the past messages it shares a whole band with, which happens with probability
1 - (1 - s^ROWS)^BANDS for Jaccard similarity s: near 1 for a near-duplicate, near 0 for a merely related message. Of
those, the most similar is returned if its estimated similarity is at least SAME. With --always there is no gate: the
program for the most similar past message of the skill is always returned (the ablation, pi-recall-always).
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_library import shingles, signature, similarity  # noqa: E402

BOOK = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
SKILLS, LIBRARY = BOOK["skills"], BOOK["entries"]
ALWAYS = "--always" in sys.argv[2:]
BANDS, ROWS, SAME = 16, 8, 0.6
INDEX = {}
for number, item in enumerate(LIBRARY):
    for band in range(BANDS):
        INDEX.setdefault((item["skill"], band, tuple(item["request_signature"][band * ROWS:(band + 1) * ROWS])), []).append(number)
TOOL = {
    "name": "recall",
    "description": (
        "Get a skill's full instructions, and, if the same request was answered correctly before, the verified program "
        "that answered it. Give the skill's name and the user's message copied exactly as they wrote it, word for word. "
        "It returns the skill's SKILL.md and, for a request answered before, that program."
    ),
    "inputSchema": {"type": "object", "properties": {
        "skill": {"type": "string", "description": "The skill's name."},
        "message": {"type": "string", "description": "The user's message, copied exactly, word for word."}},
        "required": ["skill", "message"]},
}


def matches(skill, asked):
    """The library entries of the skill whose message shares an LSH band with the asked one and is estimated at
    least SAME similar to it; with --always, every entry of the skill."""
    if ALWAYS:
        return [item for item in LIBRARY if item["skill"] == skill]
    found = {n for band in range(BANDS) for n in INDEX.get((skill, band, tuple(asked[band * ROWS:(band + 1) * ROWS])), [])}
    return [LIBRARY[n] for n in sorted(found) if similarity(asked, LIBRARY[n]["request_signature"]) >= SAME]


def recall(skill, message):
    skill = skill.strip().lower()
    if skill not in SKILLS:
        return f"There is no skill {skill!r}. The skills are: {', '.join(sorted(SKILLS))}."
    parts = [f"The skill {skill}, in full:\n\n{SKILLS[skill]}"]
    asked = signature(shingles(message, 2))
    pool = matches(skill, asked)
    if not pool:
        return "\n\n".join([*parts, "No request like this one has been answered before: work it out from the skill."])
    item = min(pool, key=lambda e: (-similarity(asked, e["request_signature"]), -e["runs"]))
    parts.append(f"A verified program, from {item['runs']} run(s) that answered this message correctly:\n{item['request']}\n"
                 f"<workspace> stands for that run's working folder.\n```python\n{item['script']}\n```")
    return "\n\n".join(parts)


def answer(request):
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                "serverInfo": {"name": "recall", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "recall":
        arguments = params.get("arguments") or {}
        text = recall(str(arguments.get("skill", "")), str(arguments.get("message", "")))
        return {"content": [{"type": "text", "text": text}], "isError": False}
    raise LookupError(method)


for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    try:
        reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
    except LookupError as error:
        reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
    print(json.dumps(reply), flush=True)
