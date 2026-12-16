"""Minimal stdio MCP transport for a single workspace tool."""

import json
import sys


def serve(tool, description, fields, required):
    schema = dict(type="object", properties=fields, required=required, additionalProperties=False)
    spec = dict(name=tool.__name__, description=description, inputSchema=schema)
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        method = request["method"]
        params = request.get("params") or {}
        reply = {"jsonrpc": "2.0", "id": request["id"]}
        if method == "initialize":
            reply["result"] = dict(protocolVersion=params["protocolVersion"], capabilities={"tools": {}},
                                   serverInfo={"name": tool.__name__, "version": "1"})
        elif method == "ping":
            reply["result"] = {}
        elif method == "tools/list":
            reply["result"] = {"tools": [spec]}
        elif method == "tools/call" and params.get("name") == tool.__name__:
            try:
                text, failed = tool(**params.get("arguments", {})), False
            except Exception as exc:
                text, failed = f"{type(exc).__name__}: {exc}", True
            reply["result"] = dict(content=[dict(type="text", text=text)], isError=failed)
        else:
            reply["error"] = dict(code=-32601, message=f"Unknown method or tool: {method}")
        print(json.dumps(reply), flush=True)
