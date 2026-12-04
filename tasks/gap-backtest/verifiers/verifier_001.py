"""Use case 001 of gap-backtest: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/gap-backtest/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, a .jsonl file's lines each parsed, a binary file's {"sha256": <hex digest>}, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import hashlib
import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'gaps_at_cutoff': 4,
                 'emerged': [{'a': 'ceiling-a', 'b': 'ceiling-b'}, {'a': 'grow-a', 'b': 'grow-b'}]},
 'gaps/edge-cases-2018-2019-m4-t0.800-j0.250.json': {'gap_set_id': 'edge-cases-2018-2019-m4-t0.800-j0.250',
                                                     'dataset': 'edge-cases',
                                                     'first_year': 2018,
                                                     'last_year': 2019,
                                                     'min_papers': 4,
                                                     'threshold': '0.80',
                                                     'max_jaccard': '0.25',
                                                     'corpus_first_year': 2018,
                                                     'corpus_last_year': 2021,
                                                     'related_pairs': 5,
                                                     'gap_count': 4,
                                                     'gaps': [{'a': 'ceiling-a',
                                                               'b': 'ceiling-b',
                                                               'intersection': 2,
                                                               'union': 8,
                                                               'together_by_year': [0, 2, 2, 0]},
                                                              {'a': 'grow-a',
                                                               'b': 'grow-b',
                                                               'intersection': 0,
                                                               'union': 8,
                                                               'together_by_year': [0, 0, 1, 1]},
                                                              {'a': 'overlap-a',
                                                               'b': 'overlap-b',
                                                               'intersection': 1,
                                                               'union': 9,
                                                               'together_by_year': [0, 1, 1, 0]},
                                                              {'a': 'stall-a',
                                                               'b': 'stall-b',
                                                               'intersection': 0,
                                                               'union': 8,
                                                               'together_by_year': [0, 0, 0, 1]}]},
 'counts/edge-cases-2018-2019-m4-t0.800-j0.250.2020-2021.json': {'gap_set_id': 'edge-cases-2018-2019-m4-t0.800-j0.250',
                                                                 'dataset': 'edge-cases',
                                                                 'first_year': 2020,
                                                                 'last_year': 2021,
                                                                 'counts': [{'a': 'ceiling-a',
                                                                             'b': 'ceiling-b',
                                                                             'count': 2},
                                                                            {'a': 'grow-a',
                                                                             'b': 'grow-b',
                                                                             'count': 2},
                                                                            {'a': 'overlap-a',
                                                                             'b': 'overlap-b',
                                                                             'count': 1},
                                                                            {'a': 'stall-a',
                                                                             'b': 'stall-b',
                                                                             'count': 1}]}}


def check(run):
    workspace = Path(run) / "workspace"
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
