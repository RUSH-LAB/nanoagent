"""Use case 001 of sportsbrief-dedup: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/sportsbrief-dedup/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'corpus': 'week-03',
                 'shingle_size': 3,
                 'min_similarity_percent': 60,
                 'redundant': [{'report': 'r02', 'duplicate_of': 'r01', 'similarity_percent': 71.1111},
                               {'report': 'r03', 'duplicate_of': 'r02', 'similarity_percent': 63.2653},
                               {'report': 'r05', 'duplicate_of': 'r04', 'similarity_percent': 100.0},
                               {'report': 'r08', 'duplicate_of': 'r07', 'similarity_percent': 100.0}],
                 'kept': ['r01', 'r04', 'r06', 'r07', 'r09', 'r10']},
 'dedup/week-03-k3.json': {'corpus': 'week-03',
                           'corpus_sha256': 'f734894b9a57602b5a0f0fec324b81316beb478d436342bc8f313e1617d09b4f',
                           'reports': [{'id': 'r01',
                                        'published': '2026-11-04T03:00:00Z',
                                        'source': 'Summit Herald',
                                        'text': 'The Summit Foxes clinched the top seed with a 96-90 win '
                                                'over the Harbor Lynx on Monday. Teo Lindqvist scored 28 '
                                                'points, and the Foxes closed the game on a 12-2 run over '
                                                'the final three minutes.'},
                                       {'id': 'r02',
                                        'published': '2026-11-04T03:20:00Z',
                                        'source': 'Coast Sports Desk',
                                        'text': 'The Summit Foxes clinched the top seed with a 96-90 win '
                                                'over the Harbor Lynx on Monday. Teo Lindqvist scored 28 '
                                                'points, and the Foxes finished the night on a 12-2 run over '
                                                'the final three minutes to seal it.'},
                                       {'id': 'r03',
                                        'published': '2026-11-04T04:00:00Z',
                                        'source': 'Foxes Fan Wire',
                                        'text': 'Summit clinched the top seed on Monday with a 96-90 win '
                                                'over the Harbor Lynx at home. Teo Lindqvist scored 28 '
                                                'points, and the Foxes finished the night on a 12-2 run over '
                                                'the final three minutes to seal it.'},
                                       {'id': 'r04',
                                        'published': '2026-11-04T05:15:00Z',
                                        'source': 'Harbor Wire',
                                        'text': "Harbor Lynx forward Mara Okafor left Monday's loss in the "
                                                'third quarter with a bruised right knee and did not return; '
                                                'the team called the injury day-to-day.'},
                                       {'id': 'r05',
                                        'published': '2026-11-04T05:40:00Z',
                                        'source': 'Coast Sports Desk',
                                        'text': "Harbor Lynx forward Mara Okafor left Monday's loss in the "
                                                'third quarter with a bruised right knee and did not return; '
                                                'the team called the injury day-to-day.'},
                                       {'id': 'r06',
                                        'published': '2026-11-05T02:00:00Z',
                                        'source': 'Bayou Bulletin',
                                        'text': 'The Bayou Herons beat the Prairie Bison 110-108 in overtime '
                                                'on Tuesday; Jalen Petrov missed a jumper at the buzzer that '
                                                'would have won it for the Bison.'},
                                       {'id': 'r07',
                                        'published': '2026-11-05T02:30:00Z',
                                        'source': 'Prairie Post',
                                        'text': 'The Bayou Herons beat the Prairie Bison 110-106 in overtime '
                                                'on Tuesday; Jalen Petrov missed a jumper at the buzzer that '
                                                'would have won it for the Bison.'},
                                       {'id': 'r08',
                                        'published': '2026-11-05T03:00:00Z',
                                        'source': 'Coast Sports Desk',
                                        'text': 'The Bayou Herons beat the Prairie Bison 110-106 in overtime '
                                                'on Tuesday; Jalen Petrov missed a jumper at the buzzer that '
                                                'would have won it for the Bison.'},
                                       {'id': 'r09',
                                        'published': '2026-11-05T14:00:00Z',
                                        'source': 'League Office',
                                        'text': 'The league announced that the playoffs will begin on '
                                                'November 14, with the top four teams hosting the first '
                                                'round.'},
                                       {'id': 'r10',
                                        'published': '2026-11-05T14:10:00Z',
                                        'source': 'Lakeside Ledger',
                                        'text': 'Lakeside Cranes center Noor Halvorsen was named player of '
                                                'the week after averaging 24 points and 13 rebounds in three '
                                                'wins.'}],
                           'shingle_size': 3,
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
