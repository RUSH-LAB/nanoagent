"""Use case 001 of survivor-alliance: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/survivor-alliance/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'scenario': {'council': {'contestants': ['Ava', 'Ben', 'Cara', 'Dan', 'Eve', 'Finn'],
                          'alliance': ['Ava', 'Cara', 'Eve'],
                          'votes': [{'voter': 'Ava', 'target': 'Ben'},
                                    {'voter': 'Ben', 'target': 'Cara'},
                                    {'voter': 'Cara', 'target': 'Dan'},
                                    {'voter': 'Dan', 'target': 'Cara'},
                                    {'voter': 'Eve', 'target': 'Ben'},
                                    {'voter': 'Finn', 'target': 'Ben'}],
                          'challenge_immune': [],
                          'format': None,
                          'revotes': [{'voter': 'Ava', 'target': 'Cara'},
                                      {'voter': 'Ben', 'target': 'Cara'},
                                      {'voter': 'Eve', 'target': 'Cara'},
                                      {'voter': 'Finn', 'target': 'Dan'}]},
              'plays': [{'id': 'Eve-idol', 'owner': 'Eve', 'kind': 'idol', 'target': 'Ben'},
                        {'id': 'Ava-extra', 'owner': 'Ava', 'kind': 'extra_vote', 'target': 'Dan'},
                        {'id': 'Dan-block', 'owner': 'Dan', 'kind': 'vote_block', 'target': 'Eve'}],
              'perspective': 'Ava',
              'resolution_facts': None},
 'outcome': {'stage': 'complete',
             'eliminated': 'Cara',
             'alliance_survives': False,
             'alliance_remaining': ['Ava', 'Eve'],
             'initial_tally': [{'contestant': 'Ava', 'votes': 0},
                               {'contestant': 'Ben', 'votes': 0},
                               {'contestant': 'Cara', 'votes': 2},
                               {'contestant': 'Dan', 'votes': 2},
                               {'contestant': 'Eve', 'votes': 0},
                               {'contestant': 'Finn', 'votes': 0}],
             'nullified_votes': 2,
             'revote_tally': [{'contestant': 'Ava', 'votes': 0},
                              {'contestant': 'Ben', 'votes': 0},
                              {'contestant': 'Cara', 'votes': 3},
                              {'contestant': 'Dan', 'votes': 1},
                              {'contestant': 'Eve', 'votes': 0},
                              {'contestant': 'Finn', 'votes': 0}],
             'resolution': 'revote',
             'tied_contestants': ['Cara', 'Dan'],
             'revote_voters': ['Ava', 'Ben', 'Eve', 'Finn'],
             'rock_drawers': [],
             'fire_contestants': [],
             'needed_facts': []},
 'personal_outcome': 'ally_goes_home',
 'idol_recipients': ['Ben'],
 'blocked_voters': ['Eve'],
 'extra_votes': [{'voter': 'Ava', 'target': 'Dan'}]}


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
