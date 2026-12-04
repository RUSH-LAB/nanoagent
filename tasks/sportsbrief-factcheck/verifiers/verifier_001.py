"""Use case 001 of sportsbrief-factcheck: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/sportsbrief-factcheck/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'game': 'lynx-herons',
                 'verdicts': [{'claim': 'c01', 'label': 'supported', 'observed': 31},
                              {'claim': 'c02', 'label': 'contradicted', 'observed': 31},
                              {'claim': 'c03', 'label': 'supported', 'observed': 7},
                              {'claim': 'c04', 'label': 'contradicted', 'observed': 11},
                              {'claim': 'c05', 'label': 'supported', 'observed': 97},
                              {'claim': 'c06', 'label': 'supported', 'observed': 35},
                              {'claim': 'c07', 'label': 'not_found', 'observed': None},
                              {'claim': 'c08', 'label': 'contradicted', 'observed': 12},
                              {'claim': 'c09', 'label': 'supported', 'observed': 104},
                              {'claim': 'c10', 'label': 'supported', 'observed': 1}]},
 'factcheck/lynx-herons.json': {'game': 'lynx-herons',
                                'data_sha256': '63d30c793682c2fc0dadcb185de35c02fa978b12fc6085a5304b573f04dec3fe',
                                'box_score': {'home_team': 'Harbor Lynx',
                                              'away_team': 'Bayou Herons',
                                              'home_score': 104,
                                              'away_score': 97,
                                              'players': [{'player': 'Mara Okafor',
                                                           'team': 'Harbor Lynx',
                                                           'minutes': 36,
                                                           'points': 31,
                                                           'rebounds': 9,
                                                           'assists': 4},
                                                          {'player': 'Elias Tanaka',
                                                           'team': 'Harbor Lynx',
                                                           'minutes': 34,
                                                           'points': 22,
                                                           'rebounds': 5,
                                                           'assists': 7},
                                                          {'player': 'Sam Oduya',
                                                           'team': 'Harbor Lynx',
                                                           'minutes': 30,
                                                           'points': 18,
                                                           'rebounds': 11,
                                                           'assists': 2},
                                                          {'player': 'Jonah Reyes',
                                                           'team': 'Harbor Lynx',
                                                           'minutes': 28,
                                                           'points': 14,
                                                           'rebounds': 3,
                                                           'assists': 6},
                                                          {'player': 'Kira Holmgren',
                                                           'team': 'Harbor Lynx',
                                                           'minutes': 25,
                                                           'points': 19,
                                                           'rebounds': 7,
                                                           'assists': 1},
                                                          {'player': 'Theo Abara',
                                                           'team': 'Bayou Herons',
                                                           'minutes': 35,
                                                           'points': 27,
                                                           'rebounds': 6,
                                                           'assists': 3},
                                                          {'player': 'Nikolai Oyelaran',
                                                           'team': 'Bayou Herons',
                                                           'minutes': 33,
                                                           'points': 20,
                                                           'rebounds': 12,
                                                           'assists': 2},
                                                          {'player': 'Celeste Varga',
                                                           'team': 'Bayou Herons',
                                                           'minutes': 31,
                                                           'points': 16,
                                                           'rebounds': 4,
                                                           'assists': 8},
                                                          {'player': 'Imani Laurent',
                                                           'team': 'Bayou Herons',
                                                           'minutes': 27,
                                                           'points': 18,
                                                           'rebounds': 5,
                                                           'assists': 1},
                                                          {'player': 'Ruben Castillo',
                                                           'team': 'Bayou Herons',
                                                           'minutes': 22,
                                                           'points': 16,
                                                           'rebounds': 8,
                                                           'assists': 2}]},
                                'claims': [{'id': 'c01', 'text': 'Mara Okafor scored at least 31 points.'},
                                           {'id': 'c02', 'text': 'Mara Okafor scored more than 31 points.'},
                                           {'id': 'c03',
                                            'text': 'Elias Tanaka handed out exactly 7 assists.'},
                                           {'id': 'c04', 'text': 'Sam Oduya grabbed at most 10 rebounds.'},
                                           {'id': 'c05',
                                            'text': 'The Bayou Herons scored fewer than 100 points.'},
                                           {'id': 'c06', 'text': 'Theo Abara played more than 30 minutes.'},
                                           {'id': 'c07', 'text': 'Rosa Quintero scored at least 10 points.'},
                                           {'id': 'c08',
                                            'text': 'Nikolai Oyelaran grabbed exactly 11 rebounds.'},
                                           {'id': 'c09',
                                            'text': 'The Harbor Lynx scored exactly 104 points.'},
                                           {'id': 'c10',
                                            'text': 'Kira Holmgren handed out fewer than 2 assists.'}],
                                'written_at': '2099-01-01T00:00:00Z'}}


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
