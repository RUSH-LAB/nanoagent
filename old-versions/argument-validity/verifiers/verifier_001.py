"""Use case 001 of argument-validity: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/argument-validity/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'argument': {'propositions': [{'name': 'A', 'meaning': 'Ava attends the conference'},
                               {'name': 'B', 'meaning': 'Ben registers'},
                               {'name': 'C', 'meaning': 'Clara volunteers'},
                               {'name': 'D', 'meaning': 'Dana volunteers'},
                               {'name': 'E', 'meaning': 'The budget is approved'}],
              'premises': [{'text': 'Ava attends the conference if and only if Ben registers and either '
                                    'Clara or Dana volunteers.',
                            'formula': 'A <-> (B and (C or D))'},
                           {'text': 'Exactly one of Clara and Dana volunteers.', 'formula': 'C xor D'},
                           {'text': 'If Ben registers, then Clara volunteers or the budget is approved.',
                            'formula': 'B -> (C or E)'},
                           {'text': 'The budget is not approved.', 'formula': 'not E'},
                           {'text': 'Ben registers.', 'formula': 'B'}],
              'conclusion': {'text': 'Therefore, Ava attends the conference.', 'formula': 'A'}},
 'validity': 'valid',
 'premises_consistent': True,
 'counterexample': [],
 'consistency_witness': [{'proposition': 'A', 'value': True},
                         {'proposition': 'B', 'value': True},
                         {'proposition': 'C', 'value': True},
                         {'proposition': 'D', 'value': False},
                         {'proposition': 'E', 'value': False}],
 'validity_certificate': [0],
 'inconsistency_certificate': []}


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
