"""Use case 001 of spec-from-openapi: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/spec-from-openapi/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, a .jsonl file's lines each parsed, a binary file's {"sha256": <hex digest>}, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import hashlib
import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'path': 'spec.json'},
 '.ledger/calls.jsonl': [{'call_id': 'call-0001',
                          'input': {'document': 'aqua-metrics',
                                    'method': 'GET',
                                    'params': [],
                                    'path': '/v1/alerts'},
                          'response': {'body': '{"items": [{"id": "al-001", "kind": "temperature", '
                                               '"raised_on": "2026-04-01", "severity": "low", "station_id": '
                                               '"ST-006"}, {"id": "al-002", "kind": "outage", "raised_on": '
                                               '"2026-04-02", "severity": "high", "station_id": "ST-002"}, '
                                               '{"id": "al-003", "kind": "turbidity", "raised_on": '
                                               '"2026-04-03", "severity": "medium", "station_id": "ST-007"}, '
                                               '{"id": "al-004", "kind": "temperature", "raised_on": '
                                               '"2026-04-04", "severity": "low", "station_id": "ST-003"}, '
                                               '{"id": "al-005", "kind": "outage", "raised_on": '
                                               '"2026-04-05", "severity": "high", "station_id": "ST-008"}], '
                                               '"limit": 5, "offset": 0, "total": 13}'},
                          'tool': 'probe'},
                         {'call_id': 'call-0002',
                          'input': {'document': 'aqua-metrics',
                                    'method': 'GET',
                                    'params': [{'name': 'page', 'value': '2'}],
                                    'path': '/v1/alerts'},
                          'response': {'body': '{"items": [{"id": "al-001", "kind": "temperature", '
                                               '"raised_on": "2026-04-01", "severity": "low", "station_id": '
                                               '"ST-006"}, {"id": "al-002", "kind": "outage", "raised_on": '
                                               '"2026-04-02", "severity": "high", "station_id": "ST-002"}, '
                                               '{"id": "al-003", "kind": "turbidity", "raised_on": '
                                               '"2026-04-03", "severity": "medium", "station_id": "ST-007"}, '
                                               '{"id": "al-004", "kind": "temperature", "raised_on": '
                                               '"2026-04-04", "severity": "low", "station_id": "ST-003"}, '
                                               '{"id": "al-005", "kind": "outage", "raised_on": '
                                               '"2026-04-05", "severity": "high", "station_id": "ST-008"}], '
                                               '"limit": 5, "offset": 0, "total": 13}'},
                          'tool': 'probe'},
                         {'call_id': 'call-0003',
                          'input': {'document': 'aqua-metrics',
                                    'method': 'GET',
                                    'params': [{'name': 'offset', 'value': '5'}],
                                    'path': '/v1/alerts'},
                          'response': {'body': '{"items": [{"id": "al-006", "kind": "turbidity", '
                                               '"raised_on": "2026-04-06", "severity": "low", "station_id": '
                                               '"ST-004"}, {"id": "al-007", "kind": "temperature", '
                                               '"raised_on": "2026-04-07", "severity": "medium", '
                                               '"station_id": "ST-009"}, {"id": "al-008", "kind": "outage", '
                                               '"raised_on": "2026-04-08", "severity": "high", "station_id": '
                                               '"ST-005"}, {"id": "al-009", "kind": "turbidity", '
                                               '"raised_on": "2026-04-09", "severity": "low", "station_id": '
                                               '"ST-001"}, {"id": "al-010", "kind": "temperature", '
                                               '"raised_on": "2026-04-10", "severity": "medium", '
                                               '"station_id": "ST-006"}], "limit": 5, "offset": 5, "total": '
                                               '13}'},
                          'tool': 'probe'}],
 'spec.json': {'base_url': 'https://api.aquametrics.example',
               'auth': 'api_key_header',
               'auth_ref': 'AQUA_METRICS_API_KEY',
               'endpoints': [{'path': '/v1/alerts',
                              'method': 'GET',
                              'params': [],
                              'record_selector': '$.items',
                              'paginator': {'type': 'offset', 'param': 'offset', 'cursor_path': None}}]}}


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
