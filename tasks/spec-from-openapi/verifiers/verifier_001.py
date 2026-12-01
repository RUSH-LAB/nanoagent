"""Use case 001 of spec-from-openapi: are the files in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/spec-from-openapi/verifiers/verifier_001.py <workspace>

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
                          'input': {'document': 'aqua-metrics'},
                          'response': {'default_security': ['ApiKeyHeader'],
                                       'operations': [{'method': 'GET',
                                                       'params': [{'description': 'The station whose '
                                                                                  'observations to list, '
                                                                                  'e.g. ST-002',
                                                                   'location': 'query',
                                                                   'name': 'station_id',
                                                                   'required': True},
                                                                  {'description': 'Only observations on or '
                                                                                  'after this date',
                                                                   'location': 'query',
                                                                   'name': 'since',
                                                                   'required': False},
                                                                  {'description': 'How many observations to '
                                                                                  'return per response',
                                                                   'location': 'query',
                                                                   'name': 'limit',
                                                                   'required': False}],
                                                       'path': '/v1/observations',
                                                       'response_fields': ['data'],
                                                       'response_type': 'object',
                                                       'security': ['ObservationsQueryKey'],
                                                       'summary': "List one station's water-quality "
                                                                  'observations, oldest first'},
                                                      {'method': 'GET',
                                                       'params': [{'description': 'Only stations in this ISO '
                                                                                  'country code',
                                                                   'location': 'query',
                                                                   'name': 'country',
                                                                   'required': False},
                                                                  {'description': 'The page to return, from '
                                                                                  '1',
                                                                   'location': 'query',
                                                                   'name': 'page',
                                                                   'required': False},
                                                                  {'description': 'Stations per page',
                                                                   'location': 'query',
                                                                   'name': 'per_page',
                                                                   'required': False}],
                                                       'path': '/v1/stations',
                                                       'response_fields': ['page', 'results', 'total_pages'],
                                                       'response_type': 'object',
                                                       'security': None,
                                                       'summary': 'List the monitoring stations'},
                                                      {'method': 'POST',
                                                       'params': [],
                                                       'path': '/v1/stations',
                                                       'response_fields': ['station'],
                                                       'response_type': 'object',
                                                       'security': ['PartnerBearer'],
                                                       'summary': 'Register a new monitoring station '
                                                                  '(partners only)'},
                                                      {'method': 'GET',
                                                       'params': [{'description': 'Only alerts of this '
                                                                                  'severity',
                                                                   'location': 'query',
                                                                   'name': 'severity',
                                                                   'required': False},
                                                                  {'description': 'The page to return, from '
                                                                                  '1',
                                                                   'location': 'query',
                                                                   'name': 'page',
                                                                   'required': False},
                                                                  {'description': 'How many alerts to skip',
                                                                   'location': 'query',
                                                                   'name': 'offset',
                                                                   'required': False},
                                                                  {'description': 'Alerts per response',
                                                                   'location': 'query',
                                                                   'name': 'limit',
                                                                   'required': False}],
                                                       'path': '/v1/alerts',
                                                       'response_fields': ['items',
                                                                           'limit',
                                                                           'offset',
                                                                           'total'],
                                                       'response_type': 'object',
                                                       'security': None,
                                                       'summary': 'List the alerts stations raised, newest '
                                                                  'last'},
                                                      {'method': 'GET',
                                                       'params': [],
                                                       'path': '/v1/regions',
                                                       'response_fields': [],
                                                       'response_type': 'array',
                                                       'security': None,
                                                       'summary': 'List the regions stations are grouped in'},
                                                      {'method': 'GET',
                                                       'params': [],
                                                       'path': '/v1/status',
                                                       'response_fields': ['status', 'version'],
                                                       'response_type': 'object',
                                                       'security': [],
                                                       'summary': "The service's health"}],
                                       'schemes': [{'credential_ref': 'AQUA_METRICS_API_KEY',
                                                    'description': 'Send your key in the X-Api-Key header, '
                                                                   'for example X-Api-Key: '
                                                                   'amk_live_4f9c2e7a1b8d3c6e5f0a. Hosts '
                                                                   'keep it in the credential named '
                                                                   'AQUA_METRICS_API_KEY.',
                                                    'location': 'header',
                                                    'name': 'ApiKeyHeader',
                                                    'param_name': 'X-Api-Key',
                                                    'scheme': None,
                                                    'type': 'apiKey'},
                                                   {'credential_ref': 'AQUA_METRICS_PARTNER_TOKEN',
                                                    'description': 'A partner token, for writes only. Hosts '
                                                                   'keep it in the credential named '
                                                                   'AQUA_METRICS_PARTNER_TOKEN.',
                                                    'location': None,
                                                    'name': 'PartnerBearer',
                                                    'param_name': None,
                                                    'scheme': 'bearer',
                                                    'type': 'http'},
                                                   {'credential_ref': 'AQUA_OBSERVATIONS_KEY',
                                                    'description': 'The observations feed is licensed apart '
                                                                   'from the rest of the API: send its own '
                                                                   'key as the api_key query parameter. '
                                                                   'Hosts keep it in the credential named '
                                                                   'AQUA_OBSERVATIONS_KEY.',
                                                    'location': 'query',
                                                    'name': 'ObservationsQueryKey',
                                                    'param_name': 'api_key',
                                                    'scheme': None,
                                                    'type': 'apiKey'}],
                                       'servers': [{'deprecated': True,
                                                    'description': 'Legacy v0 gateway. Deprecated: retired '
                                                                   'on 2026-06-30, it answers every request '
                                                                   'with 410 Gone.',
                                                    'url': 'https://v0.aquametrics.example'},
                                                   {'deprecated': False,
                                                    'description': 'Production',
                                                    'url': 'https://api.aquametrics.example'},
                                                   {'deprecated': False,
                                                    'description': 'Sandbox, with the same endpoints',
                                                    'url': 'https://sandbox.aquametrics.example'}],
                                       'title': 'Aqua Metrics API'},
                          'tool': 'read_openapi'},
                         {'call_id': 'call-0002',
                          'input': {'document': 'aqua-metrics',
                                    'method': 'GET',
                                    'params': [{'name': 'station_id', 'value': 'ST-002'}],
                                    'path': '/v1/observations'},
                          'response': {'body': '{"data": {"count": 5, "items": [{"id": "obs-008", '
                                               '"observed_on": "2026-03-01", "station_id": "ST-002", '
                                               '"temperature_c": 5.1, "turbidity_ntu": 2.6}, {"id": '
                                               '"obs-009", "observed_on": "2026-03-05", "station_id": '
                                               '"ST-002", "temperature_c": 5.8, "turbidity_ntu": 3.8}, '
                                               '{"id": "obs-010", "observed_on": "2026-03-09", "station_id": '
                                               '"ST-002", "temperature_c": 6.5, "turbidity_ntu": 1.0}, '
                                               '{"id": "obs-011", "observed_on": "2026-03-13", "station_id": '
                                               '"ST-002", "temperature_c": 7.2, "turbidity_ntu": 2.2}, '
                                               '{"id": "obs-012", "observed_on": "2026-03-17", "station_id": '
                                               '"ST-002", "temperature_c": 7.9, "turbidity_ntu": 3.4}]}, '
                                               '"next_cursor": "cursor-5"}'},
                          'tool': 'probe'},
                         {'call_id': 'call-0003',
                          'input': {'document': 'aqua-metrics',
                                    'method': 'GET',
                                    'params': [{'name': 'station_id', 'value': 'ST-002'},
                                               {'name': 'cursor', 'value': 'cursor-5'}],
                                    'path': '/v1/observations'},
                          'response': {'body': '{"data": {"count": 2, "items": [{"id": "obs-013", '
                                               '"observed_on": "2026-03-21", "station_id": "ST-002", '
                                               '"temperature_c": 8.6, "turbidity_ntu": 4.6}, {"id": '
                                               '"obs-014", "observed_on": "2026-03-25", "station_id": '
                                               '"ST-002", "temperature_c": 9.3, "turbidity_ntu": 1.8}]}, '
                                               '"next_cursor": null}'},
                          'tool': 'probe'},
                         {'call_id': 'call-0004',
                          'input': {'document': 'aqua-metrics',
                                    'method': 'GET',
                                    'params': [{'name': 'station_id', 'value': 'ST-002'},
                                               {'name': 'limit', 'value': '2'}],
                                    'path': '/v1/observations'},
                          'response': {'body': '{"data": {"count": 5, "items": [{"id": "obs-008", '
                                               '"observed_on": "2026-03-01", "station_id": "ST-002", '
                                               '"temperature_c": 5.1, "turbidity_ntu": 2.6}, {"id": '
                                               '"obs-009", "observed_on": "2026-03-05", "station_id": '
                                               '"ST-002", "temperature_c": 5.8, "turbidity_ntu": 3.8}, '
                                               '{"id": "obs-010", "observed_on": "2026-03-09", "station_id": '
                                               '"ST-002", "temperature_c": 6.5, "turbidity_ntu": 1.0}, '
                                               '{"id": "obs-011", "observed_on": "2026-03-13", "station_id": '
                                               '"ST-002", "temperature_c": 7.2, "turbidity_ntu": 2.2}, '
                                               '{"id": "obs-012", "observed_on": "2026-03-17", "station_id": '
                                               '"ST-002", "temperature_c": 7.9, "turbidity_ntu": 3.4}]}, '
                                               '"next_cursor": "cursor-5"}'},
                          'tool': 'probe'}],
 'spec.json': {'base_url': 'https://api.aquametrics.example',
               'auth': 'api_key_query',
               'auth_ref': 'AQUA_OBSERVATIONS_KEY',
               'endpoints': [{'path': '/v1/observations',
                              'method': 'GET',
                              'params': [{'name': 'station_id', 'value': 'ST-002'}],
                              'record_selector': '$.data.items',
                              'paginator': {'type': 'cursor',
                                            'param': 'cursor',
                                            'cursor_path': '$.next_cursor'}}]}}


def check(workspace):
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
