"""Read-only workspace layout previews for DSH over MCP stdio."""
import csv
import io
import json
import os
import sys
from pathlib import Path

TOOL = {"name": "inspect", "description": "List workspace files with bounded layout samples.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}}


def shape(x, depth=0):
    if depth >= 3:
        return type(x).__name__
    if isinstance(x, dict):
        return {k[:40]: shape(v, depth+1) for k, v in list(x.items())[:6]}
    if isinstance(x, list):
        return [shape(x[0], depth+1)] if x else []
    return type(x).__name__


def preview(p):
    with p.open('rb') as f:
        raw = f.read(65537)
    if b'\0' in raw:
        return 'binary'
    partial = len(raw) > 65536
    s = raw[:65536].decode('utf-8-sig', errors='replace')
    ext = p.suffix.lower()
    if ext == '.json' and not partial:
        return json.dumps(shape(json.loads(s)), ensure_ascii=False)
    if ext in ('.csv', '.tsv'):
        choices = []
        for sep in (['\t', ',', ';', '|'] if ext == '.tsv' else [',', '\t', ';', '|']):
            rows = list(csv.reader(io.StringIO(s), delimiter=sep))
            choices.append((sum(len(r) > 1 for r in rows), sep, rows))
        _, sep, rows = max(choices, key=lambda item: item[0])
        widths = [len(row) for row in rows]
        starts = [i for i,w in enumerate(widths) if w > 1 and (i == 0 or widths[i-1] <= 1)]
        # Header candidates may follow a title, units or another table.
        ids = starts[:3] + ([starts[0]+1] if starts else [0])
        sample = {i+1: rows[i][:10] for i in ids if i < len(rows)}
        return (f'sep={sep!r} records={len(rows)} max_cols={max(widths,default=0)} '
                + 'sample(1-based)=' + json.dumps(sample, ensure_ascii=False))
    lines = [x.strip() for x in s.splitlines() if x.strip()]
    heads = [x for x in lines if x.startswith('#') or x.isupper()]
    return 'headings/sample ' + ' | '.join((heads or lines)[:3])


def inspect():
    paths = []
    for root, dirs, files in os.walk('.'):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and not Path(root,d).is_symlink())
        for name in sorted(files):
            p = Path(root,name)
            if not name.startswith('.') and not p.is_symlink() and p.is_file():
                paths.append(p)
        if len(paths) >= 20:
            break
    lines = []
    for p in paths[:20]:
        try:
            msg = ('prefix only ' if p.stat().st_size > 65536 else '') + preview(p)
        except (OSError, ValueError, csv.Error, RecursionError):
            msg = 'inspect directly'
        lines.append(json.dumps(str(p),ensure_ascii=False) + ' ' + (msg[:337]+'...' if len(msg)>340 else msg))
    out = '\n'.join(lines) or 'No visible files. Use glob if needed.'
    if len(out)>1200 or len(paths)>=20:
        out = out[:1160]+'... truncated; use glob for all files'
    return out


def answer(method, params):
    if method == 'initialize':
        return {'protocolVersion': params.get('protocolVersion','2025-06-18'),
                'capabilities': {'tools': {}}, 'serverInfo': {'name':'schema','version':'1.0.0'}}
    if method == 'ping':
        return {}
    if method == 'tools/list':
        return {'tools':[TOOL]}
    if method == 'tools/call' and params.get('name') == 'inspect':
        if params.get('arguments'):
            return {'content':[{'type':'text','text':'No arguments allowed.'}],'isError':True}
        return {'content':[{'type':'text','text':inspect()}],'isError':False}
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
