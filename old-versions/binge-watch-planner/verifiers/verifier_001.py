"""Use case 001 of binge-watch-planner: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/binge-watch-planner/verifiers/verifier_001.py <run folder>

This case has several correct answers: the run token is the agent's own choice of 16 lowercase hex digits, so
check() takes EXPECTED with its run token swapped for the one answer.json names and requires every file to equal
it exactly.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'task': {'watchlist': 'watchlist.json', 'free_time': 'free_time.json'},
                 'run': '8ff82d4bea3ab23e',
                 'days': [{'date': '2026-03-02',
                           'episodes': [{'show': 'Glass Harbour', 'episode': 1, 'end': '2026-03-02 19:45'}]},
                          {'date': '2026-03-03',
                           'episodes': [{'show': 'Glass Harbour', 'episode': 2, 'end': '2026-03-03 21:00'},
                                        {'show': 'The Ninth Kitchen',
                                         'episode': 1,
                                         'end': '2026-03-03 21:30'},
                                        {'show': 'The Ninth Kitchen',
                                         'episode': 2,
                                         'end': '2026-03-03 22:00'}]},
                          {'date': '2026-03-04', 'episodes': []},
                          {'date': '2026-03-05',
                           'episodes': [{'show': 'The Ninth Kitchen',
                                         'episode': 3,
                                         'end': '2026-03-05 00:00'},
                                        {'show': 'Saltmarsh', 'episode': 1, 'end': '2026-03-05 00:25'}]},
                          {'date': '2026-03-06', 'episodes': []},
                          {'date': '2026-03-07',
                           'episodes': [{'show': 'Saltmarsh', 'episode': 2, 'end': '2026-03-07 10:50'}]},
                          {'date': '2026-03-08', 'episodes': []}],
                 'shows': [{'show': 'Glass Harbour',
                            'outcome': 'left',
                            'finished_at': None,
                            'unwatched': [3, 4]},
                           {'show': 'Saltmarsh',
                            'outcome': 'finished',
                            'finished_at': '2026-03-07 10:50',
                            'unwatched': []},
                           {'show': 'The Ninth Kitchen',
                            'outcome': 'finished',
                            'finished_at': '2026-03-05 00:00',
                            'unwatched': []}]},
 'reports/8ff82d4bea3ab23e/free_time.json': {'run': '8ff82d4bea3ab23e', 'free_time': 'free_time.json'},
 'reports/8ff82d4bea3ab23e/plan.json': {'days': {'2026-03-02': [{'show': 'Glass Harbour',
                                                                 'episode': 1,
                                                                 'end': '2026-03-02 19:45'}],
                                                 '2026-03-03': [{'show': 'Glass Harbour',
                                                                 'episode': 2,
                                                                 'end': '2026-03-03 21:00'},
                                                                {'show': 'The Ninth Kitchen',
                                                                 'episode': 1,
                                                                 'end': '2026-03-03 21:30'},
                                                                {'show': 'The Ninth Kitchen',
                                                                 'episode': 2,
                                                                 'end': '2026-03-03 22:00'}],
                                                 '2026-03-04': [],
                                                 '2026-03-05': [{'show': 'The Ninth Kitchen',
                                                                 'episode': 3,
                                                                 'end': '2026-03-05 00:00'},
                                                                {'show': 'Saltmarsh',
                                                                 'episode': 1,
                                                                 'end': '2026-03-05 00:25'}],
                                                 '2026-03-06': [],
                                                 '2026-03-07': [{'show': 'Saltmarsh',
                                                                 'episode': 2,
                                                                 'end': '2026-03-07 10:50'}],
                                                 '2026-03-08': []},
                                        'shows': {'Glass Harbour': {'outcome': 'left',
                                                                    'finished_at': None,
                                                                    'unwatched': [3, 4]},
                                                  'The Ninth Kitchen': {'outcome': 'finished',
                                                                        'finished_at': '2026-03-05 00:00',
                                                                        'unwatched': []},
                                                  'Saltmarsh': {'outcome': 'finished',
                                                                'finished_at': '2026-03-07 10:50',
                                                                'unwatched': []}},
                                        'task': {'watchlist': 'watchlist.json',
                                                 'free_time': 'free_time.json'}},
 'reports/8ff82d4bea3ab23e/run.json': {'run': '8ff82d4bea3ab23e'},
 'reports/8ff82d4bea3ab23e/watchlist.json': {'run': '8ff82d4bea3ab23e', 'watchlist': 'watchlist.json'}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    root = Path(workspace)
    try:
        answer = json.loads((root / "answer.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError):
        return {"correct": False, "reason": "answer.json is missing or not JSON"}
    run = answer.get("run") if isinstance(answer, dict) else None
    if not isinstance(run, str) or not re.fullmatch(r"[0-9a-f]{16}", run):
        return {"correct": False, "reason": f"run {run!r} is not 16 lowercase hex digits"}
    token = EXPECTED["answer.json"]["run"]
    wanted = json.loads(json.dumps(EXPECTED).replace(token, run))
    for rel, want in wanted.items():
        try:
            got = json.loads((root / rel).read_text(encoding="utf-8"))
        except (OSError, ValueError, UnicodeError):
            return {"correct": False, "reason": f"{rel} is missing or not JSON"}
        if got != want:
            if isinstance(want, dict) and isinstance(got, dict):
                field = next((key for key in want if got.get(key) != want[key]), None) or next(key for key in got if key not in want)
                return {"correct": False, "reason": f"{rel}: {field} differs from expected"}
            return {"correct": False, "reason": f"{rel} differs from expected"}
    return {"correct": True, "reason": "every file equals the expected one"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
