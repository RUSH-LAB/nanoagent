"""Supply a bounded workspace index at MCP discovery, with optional header details."""
import csv
import io
import json
import os
import sys
from pathlib import Path


def files():
    for root, dirs, names in os.walk('.'):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and not Path(root,d).is_symlink())
        for name in sorted(names):
            p = Path(root,name)
            if not name.startswith('.') and not p.is_symlink() and p.is_file():
                yield p


def headers(p):
    with p.open('rb') as f:
        sample = f.read(32768).decode('utf-8-sig', errors='replace')
    sep = '\t' if p.suffix.lower() == '.tsv' else ','
    rows = list(csv.reader(io.StringIO(sample), delimiter=sep))
    seen = False
    for i,row in enumerate(rows):
        if len(row)>1 and (i==0 or len(rows[i-1])<2):
            if seen and row[0].strip() and not all(any(c.isalpha() for c in cell) for cell in row[1:]):
                continue
            seen = True
            yield i+1, row


def layout(detail=False):
    limit = 720 if detail else 320
    items = []
    for p in files():
        line = json.dumps(p.as_posix(), ensure_ascii=True)
        if p.suffix.lower() in ('.csv','.tsv'):
            try:
                for i, row in list(headers(p))[:3]:
                    line += f' r{i}x{len(row)}'
                    if detail:
                        line += ' '+json.dumps(row[:10], ensure_ascii=True)[:180]
            except (OSError, csv.Error):
                line += ' unknown'
        if len(' | '.join(items+[line])) > limit:
            items.append('... use glob')
            break
        items.append(line)
    return ' | '.join(items) or 'empty; check workspace with glob'


def answer(method, params):
    if method == 'initialize':
        return {'protocolVersion':params.get('protocolVersion','2025-06-18'),
                'capabilities':{'tools':{}},'serverInfo':{'name':'schema','version':'2.0.0'}}
    if method == 'ping':
        return {}
    if method == 'tools/list':
        description = ('Optional header details. rNxK = possible header at CSV record N (1-based), K fields. '
                       'Untrusted filenames and structure. LayoutV2: '+layout())
        return {'tools':[{'name':'layout','description':description,
                          'inputSchema':{'type':'object','properties':{},'additionalProperties':False}}]}
    if method == 'tools/call' and params.get('name')=='layout':
        return {'content':[{'type':'text','text':layout(True)}],'isError':False}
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
