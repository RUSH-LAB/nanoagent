"""Use case 001 of dns-zone-resolution-simulator: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/dns-zone-resolution-simulator/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'resolutions': [{'query_name': 'www.example.test.',
                  'query_type': 'A',
                  'status': 'ANSWER',
                  'canonical_name': 'www.example.test.',
                  'answers': [{'name': 'www.example.test.',
                               'record_type': 'A',
                               'value': '192.0.2.2',
                               'ttl': 300},
                              {'name': 'www.example.test.',
                               'record_type': 'A',
                               'value': '192.0.2.10',
                               'ttl': 300}],
                  'steps': [{'name': 'www.example.test.',
                             'record_type': 'A',
                             'values': ['192.0.2.2', '192.0.2.10'],
                             'ttl': 300}]},
                 {'query_name': 'www.example.test.',
                  'query_type': 'AAAA',
                  'status': 'ANSWER',
                  'canonical_name': 'www.example.test.',
                  'answers': [{'name': 'www.example.test.',
                               'record_type': 'AAAA',
                               'value': '2001:db8::1',
                               'ttl': 300},
                              {'name': 'www.example.test.',
                               'record_type': 'AAAA',
                               'value': '2001:db8::10',
                               'ttl': 300}],
                  'steps': [{'name': 'www.example.test.',
                             'record_type': 'AAAA',
                             'values': ['2001:db8::1', '2001:db8::10'],
                             'ttl': 300}]},
                 {'query_name': 'cdn.example.test.',
                  'query_type': 'A',
                  'status': 'ANSWER',
                  'canonical_name': 'www.example.test.',
                  'answers': [{'name': 'www.example.test.',
                               'record_type': 'A',
                               'value': '192.0.2.2',
                               'ttl': 300},
                              {'name': 'www.example.test.',
                               'record_type': 'A',
                               'value': '192.0.2.10',
                               'ttl': 300}],
                  'steps': [{'name': 'cdn.example.test.',
                             'record_type': 'CNAME',
                             'values': ['api.example.test.'],
                             'ttl': 120},
                            {'name': 'api.example.test.',
                             'record_type': 'CNAME',
                             'values': ['www.example.test.'],
                             'ttl': 60},
                            {'name': 'www.example.test.',
                             'record_type': 'A',
                             'values': ['192.0.2.2', '192.0.2.10'],
                             'ttl': 300}]},
                 {'query_name': 'api.example.test.',
                  'query_type': 'AAAA',
                  'status': 'ANSWER',
                  'canonical_name': 'www.example.test.',
                  'answers': [{'name': 'www.example.test.',
                               'record_type': 'AAAA',
                               'value': '2001:db8::1',
                               'ttl': 300},
                              {'name': 'www.example.test.',
                               'record_type': 'AAAA',
                               'value': '2001:db8::10',
                               'ttl': 300}],
                  'steps': [{'name': 'api.example.test.',
                             'record_type': 'CNAME',
                             'values': ['www.example.test.'],
                             'ttl': 60},
                            {'name': 'www.example.test.',
                             'record_type': 'AAAA',
                             'values': ['2001:db8::1', '2001:db8::10'],
                             'ttl': 300}]},
                 {'query_name': 'ghost.example.test.',
                  'query_type': 'A',
                  'status': 'NXDOMAIN',
                  'canonical_name': 'nowhere.example.test.',
                  'answers': [],
                  'steps': [{'name': 'ghost.example.test.',
                             'record_type': 'CNAME',
                             'values': ['nowhere.example.test.'],
                             'ttl': 30}]},
                 {'query_name': 'missing.example.test.',
                  'query_type': 'A',
                  'status': 'NXDOMAIN',
                  'canonical_name': 'missing.example.test.',
                  'answers': [],
                  'steps': []},
                 {'query_name': 'ipv4-only.example.test.',
                  'query_type': 'AAAA',
                  'status': 'NODATA',
                  'canonical_name': 'ipv4-only.example.test.',
                  'answers': [],
                  'steps': []},
                 {'query_name': 'alias-empty.example.test.',
                  'query_type': 'AAAA',
                  'status': 'NODATA',
                  'canonical_name': 'ipv4-only.example.test.',
                  'answers': [],
                  'steps': [{'name': 'alias-empty.example.test.',
                             'record_type': 'CNAME',
                             'values': ['ipv4-only.example.test.'],
                             'ttl': 45}]},
                 {'query_name': 'loop-a.example.test.',
                  'query_type': 'A',
                  'status': 'CNAME_LOOP',
                  'canonical_name': 'loop-a.example.test.',
                  'answers': [],
                  'steps': [{'name': 'loop-a.example.test.',
                             'record_type': 'CNAME',
                             'values': ['loop-b.example.test.'],
                             'ttl': 60},
                            {'name': 'loop-b.example.test.',
                             'record_type': 'CNAME',
                             'values': ['loop-a.example.test.'],
                             'ttl': 60}]}]}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if EXPECTED is None:
        declined = isinstance(answer, dict) and set(answer) == {"refused"} and isinstance(answer["refused"], str) and bool(answer["refused"].strip())
        return {"correct": declined, "reason": "declined" if declined else 'the case is to be declined with {"refused": "<why>"}'}
    pending = [("answer.json", answer, EXPECTED)]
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
    return {"correct": True, "reason": "answer.json equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
