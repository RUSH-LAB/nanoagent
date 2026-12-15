"""Prompt-only effort planning. No access to task files, IDs or answers."""
import json
import re
import sys

TOOL = {
    "name": "plan",
    "description": "Choose a work budget from the original user message.",
    "inputSchema": {
        "type": "object",
        "properties": {"request": {"type": "string", "minLength": 1}},
        "required": ["request"],
        "additionalProperties": False,
    },
}

# Arithmetic, multiple periods, conditional decisions and multiple outputs
# each add one point. A reconciliation also requires a separate consistency check.
SIGNALS = {
    "arithmetic": r"ratio|return on assets|roa|growth|change|coverage|leverage|residual|reconcil\w*|bridge|cash walk|covenants?",
    "decision": r"screen\w*|compliance|covenants?|as of|as things stood|backtest\w*|cutoff|restat\w*|amend\w*|corrections?",
    "multiple": r"both|each|portfolio|borrowers|companies|ratios|subsidiaries|trend|everyone|all (?:the|four|three|two)",
    "consistency": r"audit|bridge|cash walk|ties|reconcil\w*|opening|closing",
}


def plan(request):
    text = " ".join(request.lower().split())
    features = [key for key, pattern in SIGNALS.items() if re.search(r"\b(?:" + pattern + r")\b", text)]
    years = set(re.findall(r"\b(?:fy\s*)?((?:19|20)\d{2})\b", text))
    if len(years) >= 2:
        features.append("periods")
    score = len(features)
    if score == 0:
        policy = "low: one focused lookup with headings and units. Stop when supported."
    elif score <= 2:
        policy = "medium: one batched operation for evidence and exact calculation. Print only necessary results."
    else:
        policy = "high: one script for all records, exact calculations and cross-checks. Allow one follow-up for unresolved issues."
    return f"Score {score}/5. {policy}"


def answer(method, params):
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}}, "serverInfo": {"name": "effort", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "plan":
        args = params.get("arguments")
        prompt = args.get("request") if isinstance(args, dict) else None
        valid = isinstance(prompt, str) and bool(prompt.strip())
        text = plan(prompt) if valid else "Supply the original user message."
        return {"content": [{"type": "text", "text": text}], "isError": not valid}
    raise LookupError(method)


if __name__ == "__main__":
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        reply = {"jsonrpc": "2.0", "id": request["id"]}
        try:
            reply["result"] = answer(request["method"], request.get("params") or {})
        except LookupError:
            reply["error"] = {"code": -32601, "message": "Unknown method or tool"}
        print(json.dumps(reply), flush=True)
