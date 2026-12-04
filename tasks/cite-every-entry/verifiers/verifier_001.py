"""Use case 001 of cite-every-entry: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/cite-every-entry/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, a .jsonl file's lines each parsed, a binary file's {"sha256": <hex digest>}, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import hashlib
import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'total': 4},
 '.ledger/calls.jsonl': [{'call_id': 'call-0001',
                          'input': {'cursor': None,
                                    'filter': {'access_methods': [],
                                               'domains': ['finance'],
                                               'formats': [],
                                               'licenses': [],
                                               'updated_since': 2023}},
                          'response': {'call_id': 'call-0001',
                                       'next_cursor': None,
                                       'sources': [{'access_method': 'file',
                                                    'domain': 'finance',
                                                    'etag': '24feb7cd3c',
                                                    'format': 'csv',
                                                    'id': 'src-011',
                                                    'license': 'cc-by',
                                                    'name': 'Equity Daily Prices',
                                                    'records': 88109,
                                                    'updated': 2024,
                                                    'version': '12'},
                                                   {'access_method': 'file',
                                                    'domain': 'finance',
                                                    'etag': '3ddc6da627',
                                                    'format': 'xml',
                                                    'id': 'src-023',
                                                    'license': 'odbl',
                                                    'name': 'Municipal Bond Issues',
                                                    'records': 3137,
                                                    'updated': 2024,
                                                    'version': '0'},
                                                   {'access_method': 'file',
                                                    'domain': 'finance',
                                                    'etag': '97883a9813',
                                                    'format': 'parquet',
                                                    'id': 'src-035',
                                                    'license': 'cc-by',
                                                    'name': 'Exchange Rate Fixings',
                                                    'records': 8165,
                                                    'updated': 2024,
                                                    'version': '3'},
                                                   {'access_method': 'file',
                                                    'domain': 'finance',
                                                    'etag': 'fe2fe4effb',
                                                    'format': 'json',
                                                    'id': 'src-047',
                                                    'license': 'proprietary',
                                                    'name': 'Corporate Filings Index',
                                                    'records': 13193,
                                                    'updated': 2024,
                                                    'version': '1.3'}]},
                          'tool': 'list_sources'},
                         {'call_id': 'call-0002',
                          'input': {'ids': ['src-011', 'src-023', 'src-035', 'src-047']},
                          'response': {'call_id': 'call-0002',
                                       'etags': [{'etag': '24feb7cd3c', 'id': 'src-011'},
                                                 {'etag': 'c0e50109d0', 'id': 'src-023'},
                                                 {'etag': '97883a9813', 'id': 'src-035'},
                                                 {'etag': 'fe2fe4effb', 'id': 'src-047'}]},
                          'tool': 'check_fresh'},
                         {'call_id': 'call-0003',
                          'input': {'id': 'src-023'},
                          'response': {'call_id': 'call-0003',
                                       'source': {'access_method': 'file',
                                                  'domain': 'finance',
                                                  'format': 'xml',
                                                  'id': 'src-023',
                                                  'license': 'odbl',
                                                  'name': 'Municipal Bond Issues',
                                                  'records': 3137,
                                                  'updated': 2024,
                                                  'version': '1'}},
                          'tool': 'get_source'}],
 'catalog.json': {'entries': [{'id': 'src-011',
                               'access_method': {'value': 'file', 'cites': 'call-0001'},
                               'updated': {'value': 2024, 'cites': 'call-0001'},
                               'records': {'value': 88109, 'cites': 'call-0001'},
                               'version': {'value': '12', 'cites': 'call-0001'}},
                              {'id': 'src-023',
                               'access_method': {'value': 'file', 'cites': 'call-0003'},
                               'updated': {'value': 2024, 'cites': 'call-0003'},
                               'records': {'value': 3137, 'cites': 'call-0003'},
                               'version': {'value': '1', 'cites': 'call-0003'}},
                              {'id': 'src-035',
                               'access_method': {'value': 'file', 'cites': 'call-0001'},
                               'updated': {'value': 2024, 'cites': 'call-0001'},
                               'records': {'value': 8165, 'cites': 'call-0001'},
                               'version': {'value': '3', 'cites': 'call-0001'}},
                              {'id': 'src-047',
                               'access_method': {'value': 'file', 'cites': 'call-0001'},
                               'updated': {'value': 2024, 'cites': 'call-0001'},
                               'records': {'value': 13193, 'cites': 'call-0001'},
                               'version': {'value': '1.3', 'cites': 'call-0001'}}]}}


def check(run):
    workspace = Path(run) / "workspace"
    pending = []
    for name in reversed(list(EXPECTED)):
        try:
            data = (Path(workspace) / name).read_bytes()
        except FileNotFoundError:
            return {"correct": False, "reason": f"there is no {name}"}
        want = EXPECTED[name]
        if isinstance(want, dict) and set(want) == {"sha256"} and not name.endswith((".json", ".jsonl")):
            digest = hashlib.sha256(data).hexdigest()
            if digest != want["sha256"]:
                return {"correct": False, "reason": f"{name} has sha256 {digest}, not {want['sha256']}"}
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return {"correct": False, "reason": f"{name} is not UTF-8 text"}
        try:
            parsed = text if isinstance(want, str) else json.loads(text) if name.endswith(".json") else [json.loads(line) for line in text.splitlines() if line.strip()] if name.endswith(".jsonl") else text
            pending.append((name, parsed, EXPECTED[name]))
        except json.JSONDecodeError as error:
            return {"correct": False, "reason": f"{name} is not JSON: {error}"}
    while pending:
        where, got, want = pending.pop()
        if isinstance(want, dict) and isinstance(got, dict):
            if set(got) != set(want):
                return {"correct": False, "reason": f"{where} has the fields {sorted(got)}, not {sorted(want)}"}
            pending += [(f"{where}.{key}", got[key], want[key]) for key in reversed(list(want))]
        elif isinstance(want, list) and isinstance(got, list):
            if len(got) != len(want):
                return {"correct": False, "reason": f"{where} has {len(got)} entries, not {len(want)}"}
            pending += [(f"{where}[{index}]", got[index], want[index]) for index in reversed(range(len(want)))]
        elif isinstance(got, bool) != isinstance(want, bool) or isinstance(got, (dict, list)) or got != want:
            return {"correct": False, "reason": f"{where} is {json.dumps(got)}, not {json.dumps(want)}"}
    return {"correct": True, "reason": "every file equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
