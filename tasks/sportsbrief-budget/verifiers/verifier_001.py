"""Use case 001 of sportsbrief-budget: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/sportsbrief-budget/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'briefing': 'morning-brief',
                 'budget_tokens': 60,
                 'selected': ['s02', 's03', 's09'],
                 'total_tokens': 59,
                 'total_importance': 22},
 'budget/morning-brief.json': {'briefing': 'morning-brief',
                               'briefing_sha256': '41101b149e503ccbd552603c7881fa7b5f2c0fc105c9042c1bfee718be653f58',
                               'snippets': [{'id': 's01',
                                             'importance': 10,
                                             'tokens': 31,
                                             'text': 'The Harbor Lynx beat the Bayou Herons 104-97 on '
                                                     'opening night behind 31 points from Mara Okafor, who '
                                                     'also grabbed 9 rebounds and hit the go-ahead jumper '
                                                     'with 48 seconds left.'},
                                            {'id': 's02',
                                             'importance': 7,
                                             'tokens': 19,
                                             'text': 'Summit Foxes beat the Prairie Bison 88-80 as Teo '
                                                     'Lindqvist scored 24 points and hit four three-pointers '
                                                     'after halftime.'},
                                            {'id': 's03',
                                             'importance': 7,
                                             'tokens': 19,
                                             'text': 'Delta Otters guard Rosa Quintero is questionable for '
                                                     'Friday with a sore left ankle, the team said on '
                                                     'Wednesday.'},
                                            {'id': 's04',
                                             'importance': 4,
                                             'tokens': 11,
                                             'text': 'The Ridge Wolves signed center Dmitri Achebe to a '
                                                     'two-year contract.'},
                                            {'id': 's05',
                                             'importance': 6,
                                             'tokens': 21,
                                             'text': 'Lakeside Cranes forward Noor Halvorsen was named '
                                                     'player of the week after averaging 24 points and 13 '
                                                     'rebounds over three wins.'},
                                            {'id': 's06',
                                             'importance': 3,
                                             'tokens': 15,
                                             'text': 'Ticket sales for the Canyon Hawks home opener passed '
                                                     '9,000 on Tuesday, the club said.'},
                                            {'id': 's07',
                                             'importance': 5,
                                             'tokens': 18,
                                             'text': 'Prairie Bison coach Ines Varga said rookie guard Luca '
                                                     'Marsh will start on Friday after a 0-3 start.'},
                                            {'id': 's08',
                                             'importance': 2,
                                             'tokens': 14,
                                             'text': 'The league will test a 14-second shot clock reset in '
                                                     'preseason games next year.'},
                                            {'id': 's09',
                                             'importance': 8,
                                             'tokens': 21,
                                             'text': 'Canyon Hawks traded forward Kofi Brennan to the '
                                                     'Lakeside Cranes for two future second-round picks, '
                                                     'both clubs confirmed on Tuesday afternoon.'}],
                               'written_at': '2099-12-31T23:59:59Z'}}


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
