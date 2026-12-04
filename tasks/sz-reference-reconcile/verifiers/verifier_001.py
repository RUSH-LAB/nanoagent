"""Use case 001 of sz-reference-reconcile: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/sz-reference-reconcile/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'path': 'results/reconcile.json',
                 'records': [{'reference': 'Alpha',
                              'bank_present': True,
                              'ledger_present': True,
                              'bank_cents': 80,
                              'ledger_cents': 75,
                              'difference_cents': 5},
                             {'reference': 'Delta',
                              'bank_present': True,
                              'ledger_present': True,
                              'bank_cents': -50,
                              'ledger_cents': -50,
                              'difference_cents': 0},
                             {'reference': 'Gamma',
                              'bank_present': False,
                              'ledger_present': True,
                              'bank_cents': 0,
                              'ledger_cents': 10,
                              'difference_cents': -10},
                             {'reference': 'Zero',
                              'bank_present': True,
                              'ledger_present': True,
                              'bank_cents': 0,
                              'ledger_cents': 0,
                              'difference_cents': 0},
                             {'reference': 'alpha',
                              'bank_present': False,
                              'ledger_present': True,
                              'bank_cents': 0,
                              'ledger_cents': 0,
                              'difference_cents': 0},
                             {'reference': 'beta',
                              'bank_present': True,
                              'ledger_present': True,
                              'bank_cents': 0,
                              'ledger_cents': 0,
                              'difference_cents': 0},
                             {'reference': 'delta',
                              'bank_present': True,
                              'ledger_present': True,
                              'bank_cents': 75,
                              'ledger_cents': 100,
                              'difference_cents': -25},
                             {'reference': 'gamma',
                              'bank_present': True,
                              'ledger_present': True,
                              'bank_cents': 200,
                              'ledger_cents': 250,
                              'difference_cents': -50},
                             {'reference': 'only-bank',
                              'bank_present': True,
                              'ledger_present': False,
                              'bank_cents': 1234,
                              'ledger_cents': 0,
                              'difference_cents': 1234},
                             {'reference': 'only-ledger',
                              'bank_present': False,
                              'ledger_present': True,
                              'bank_cents': 0,
                              'ledger_cents': -999,
                              'difference_cents': 999}],
                 'total': 2323},
 'results/reconcile.json': {'records': [{'bank_cents': 80,
                                         'bank_present': True,
                                         'difference_cents': 5,
                                         'ledger_cents': 75,
                                         'ledger_present': True,
                                         'reference': 'Alpha'},
                                        {'bank_cents': -50,
                                         'bank_present': True,
                                         'difference_cents': 0,
                                         'ledger_cents': -50,
                                         'ledger_present': True,
                                         'reference': 'Delta'},
                                        {'bank_cents': 0,
                                         'bank_present': False,
                                         'difference_cents': -10,
                                         'ledger_cents': 10,
                                         'ledger_present': True,
                                         'reference': 'Gamma'},
                                        {'bank_cents': 0,
                                         'bank_present': True,
                                         'difference_cents': 0,
                                         'ledger_cents': 0,
                                         'ledger_present': True,
                                         'reference': 'Zero'},
                                        {'bank_cents': 0,
                                         'bank_present': False,
                                         'difference_cents': 0,
                                         'ledger_cents': 0,
                                         'ledger_present': True,
                                         'reference': 'alpha'},
                                        {'bank_cents': 0,
                                         'bank_present': True,
                                         'difference_cents': 0,
                                         'ledger_cents': 0,
                                         'ledger_present': True,
                                         'reference': 'beta'},
                                        {'bank_cents': 75,
                                         'bank_present': True,
                                         'difference_cents': -25,
                                         'ledger_cents': 100,
                                         'ledger_present': True,
                                         'reference': 'delta'},
                                        {'bank_cents': 200,
                                         'bank_present': True,
                                         'difference_cents': -50,
                                         'ledger_cents': 250,
                                         'ledger_present': True,
                                         'reference': 'gamma'},
                                        {'bank_cents': 1234,
                                         'bank_present': True,
                                         'difference_cents': 1234,
                                         'ledger_cents': 0,
                                         'ledger_present': False,
                                         'reference': 'only-bank'},
                                        {'bank_cents': 0,
                                         'bank_present': False,
                                         'difference_cents': 999,
                                         'ledger_cents': -999,
                                         'ledger_present': True,
                                         'reference': 'only-ledger'}],
                            'total': 2323}}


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
