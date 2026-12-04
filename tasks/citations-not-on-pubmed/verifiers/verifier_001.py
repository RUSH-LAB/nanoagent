"""Use case 001 of citations-not-on-pubmed: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/citations-not-on-pubmed/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'unresolved': [{'kind': 'doi', 'value': '10.9999/never-published'},
                                {'kind': 'citation',
                                 'value': 'Journal of Imaginary Research|2020|1|1|Smith'}]},
 'resolution.json': {'references': [{'kind': 'doi',
                                     'value': '10.1038/171737a0',
                                     'status': 'resolved',
                                     'pmid': '13054692'},
                                    {'kind': 'doi',
                                     'value': '10.9999/never-published',
                                     'status': 'not_found',
                                     'pmid': None},
                                    {'kind': 'doi',
                                     'value': '10.9999/NEVER-PUBLISHED',
                                     'status': 'not_found',
                                     'pmid': None},
                                    {'kind': 'citation',
                                     'value': 'Science|1987|235|182|Palmenberg',
                                     'status': 'resolved',
                                     'pmid': '3026048'},
                                    {'kind': 'citation',
                                     'value': 'Journal of Imaginary Research|2020|1|1|Smith',
                                     'status': 'not_found',
                                     'pmid': None},
                                    {'kind': 'citation',
                                     'value': '  journal of imaginary research  | 2020 | 1 | 1 |  smith ',
                                     'status': 'not_found',
                                     'pmid': None},
                                    {'kind': 'citation',
                                     'value': 'Nature|1953|171|737|Watson',
                                     'status': 'resolved',
                                     'pmid': '13054692'},
                                    {'kind': 'citation',
                                     'value': 'Nature|2001|409|860|Lander',
                                     'status': 'resolved',
                                     'pmid': '11237011'}]}}


def check(run):
    workspace = Path(run) / "workspace"
    pending = []
    for name in reversed(list(EXPECTED)):
        try:
            text = (Path(workspace) / name).read_text(encoding="utf-8")
        except FileNotFoundError:
            return {"correct": False, "reason": f"there is no {name}"}
        except UnicodeDecodeError:
            return {"correct": False, "reason": f"{name} is not UTF-8 text"}
        try:
            pending.append((name, json.loads(text) if name.endswith(".json") else text, EXPECTED[name]))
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
