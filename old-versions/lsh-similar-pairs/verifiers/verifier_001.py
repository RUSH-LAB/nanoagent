"""Use case 001 of lsh-similar-pairs: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/lsh-similar-pairs/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'pairs': [{'a': 'base', 'b': 'base-same-direction'},
                           {'a': 'base', 'b': 'cos-0.90-with-base'},
                           {'a': 'base-same-direction', 'b': 'cos-0.90-with-base'},
                           {'a': 'cos-0.70-with-base', 'b': 'cos-0.90-with-base'},
                           {'a': 'cos-0.70-with-base', 'b': 'just-below-0.90-with-base'},
                           {'a': 'cos-0.70-with-base', 'b': 'ones'},
                           {'a': 'cos-0.70-with-base', 'b': 'ones-doubled'},
                           {'a': 'cos-0.80-with-base', 'b': 'cos-0.90-with-base'},
                           {'a': 'cos-0.80-with-base', 'b': 'four-three'},
                           {'a': 'cos-0.80-with-base', 'b': 'three-four'},
                           {'a': 'cos-0.80-with-base', 'b': 'three-four-doubled'},
                           {'a': 'cos-0.80-with-base', 'b': 'two-ones'},
                           {'a': 'cos-0.90-with-base', 'b': 'four-three'},
                           {'a': 'cos-0.90-with-base', 'b': 'just-below-0.90-with-base'},
                           {'a': 'four-three', 'b': 'three-four'},
                           {'a': 'four-three', 'b': 'three-four-doubled'},
                           {'a': 'four-three', 'b': 'two-ones'},
                           {'a': 'ones', 'b': 'ones-doubled'},
                           {'a': 'opposite-of-base', 'b': 'opposite-of-base-short'},
                           {'a': 'three-four', 'b': 'three-four-doubled'},
                           {'a': 'three-four', 'b': 'two-ones'},
                           {'a': 'three-four-doubled', 'b': 'two-ones'}]},
 'ledgers/edge-cases-0.900-190.json': {'dataset': 'edge-cases',
                                       'threshold': '0.90',
                                       'budget': 190,
                                       'calls': [{'run_id': 'edge-cases-1x1',
                                                  'start_rank': 1,
                                                  'count': 22,
                                                  'scored': [['base', 'base-same-direction'],
                                                             ['base', 'cos-0.90-with-base'],
                                                             ['base-same-direction', 'cos-0.90-with-base'],
                                                             ['cos-0.70-with-base', 'cos-0.90-with-base'],
                                                             ['cos-0.70-with-base',
                                                              'just-below-0.90-with-base'],
                                                             ['cos-0.70-with-base', 'ones'],
                                                             ['cos-0.70-with-base', 'ones-doubled'],
                                                             ['cos-0.80-with-base', 'cos-0.90-with-base'],
                                                             ['cos-0.80-with-base', 'four-three'],
                                                             ['cos-0.80-with-base', 'three-four'],
                                                             ['cos-0.80-with-base', 'three-four-doubled'],
                                                             ['cos-0.80-with-base', 'two-ones'],
                                                             ['cos-0.90-with-base', 'four-three'],
                                                             ['cos-0.90-with-base',
                                                              'just-below-0.90-with-base'],
                                                             ['four-three', 'three-four'],
                                                             ['four-three', 'three-four-doubled'],
                                                             ['four-three', 'two-ones'],
                                                             ['ones', 'ones-doubled'],
                                                             ['opposite-of-base', 'opposite-of-base-short'],
                                                             ['three-four', 'three-four-doubled'],
                                                             ['three-four', 'two-ones'],
                                                             ['three-four-doubled', 'two-ones']],
                                                  'skipped': 0,
                                                  'qualifying': [{'a': 'base',
                                                                  'b': 'base-same-direction',
                                                                  'dot': 500000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 250000000000},
                                                                 {'a': 'base',
                                                                  'b': 'cos-0.90-with-base',
                                                                  'dot': 900000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 1000000000000},
                                                                 {'a': 'base-same-direction',
                                                                  'b': 'cos-0.90-with-base',
                                                                  'dot': 450000000000,
                                                                  'norm_a': 250000000000,
                                                                  'norm_b': 1000000000000},
                                                                 {'a': 'cos-0.70-with-base',
                                                                  'b': 'cos-0.90-with-base',
                                                                  'dot': 940000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 1000000000000},
                                                                 {'a': 'cos-0.70-with-base',
                                                                  'b': 'just-below-0.90-with-base',
                                                                  'dot': 950000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 1030000000000},
                                                                 {'a': 'cos-0.70-with-base',
                                                                  'b': 'ones',
                                                                  'dot': 180000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 40000000000},
                                                                 {'a': 'cos-0.70-with-base',
                                                                  'b': 'ones-doubled',
                                                                  'dot': 360000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 160000000000},
                                                                 {'a': 'cos-0.80-with-base',
                                                                  'b': 'cos-0.90-with-base',
                                                                  'dot': 900000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 1000000000000},
                                                                 {'a': 'cos-0.80-with-base',
                                                                  'b': 'four-three',
                                                                  'dot': 500000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 250000000000},
                                                                 {'a': 'cos-0.80-with-base',
                                                                  'b': 'three-four',
                                                                  'dot': 480000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 250000000000},
                                                                 {'a': 'cos-0.80-with-base',
                                                                  'b': 'three-four-doubled',
                                                                  'dot': 960000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 1000000000000},
                                                                 {'a': 'cos-0.80-with-base',
                                                                  'b': 'two-ones',
                                                                  'dot': 140000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 20000000000},
                                                                 {'a': 'cos-0.90-with-base',
                                                                  'b': 'four-three',
                                                                  'dot': 450000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 250000000000},
                                                                 {'a': 'cos-0.90-with-base',
                                                                  'b': 'just-below-0.90-with-base',
                                                                  'dot': 1010000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 1030000000000},
                                                                 {'a': 'four-three',
                                                                  'b': 'three-four',
                                                                  'dot': 240000000000,
                                                                  'norm_a': 250000000000,
                                                                  'norm_b': 250000000000},
                                                                 {'a': 'four-three',
                                                                  'b': 'three-four-doubled',
                                                                  'dot': 480000000000,
                                                                  'norm_a': 250000000000,
                                                                  'norm_b': 1000000000000},
                                                                 {'a': 'four-three',
                                                                  'b': 'two-ones',
                                                                  'dot': 70000000000,
                                                                  'norm_a': 250000000000,
                                                                  'norm_b': 20000000000},
                                                                 {'a': 'ones',
                                                                  'b': 'ones-doubled',
                                                                  'dot': 80000000000,
                                                                  'norm_a': 40000000000,
                                                                  'norm_b': 160000000000},
                                                                 {'a': 'opposite-of-base',
                                                                  'b': 'opposite-of-base-short',
                                                                  'dot': 500000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 250000000000},
                                                                 {'a': 'three-four',
                                                                  'b': 'three-four-doubled',
                                                                  'dot': 500000000000,
                                                                  'norm_a': 250000000000,
                                                                  'norm_b': 1000000000000},
                                                                 {'a': 'three-four',
                                                                  'b': 'two-ones',
                                                                  'dot': 70000000000,
                                                                  'norm_a': 250000000000,
                                                                  'norm_b': 20000000000},
                                                                 {'a': 'three-four-doubled',
                                                                  'b': 'two-ones',
                                                                  'dot': 140000000000,
                                                                  'norm_a': 1000000000000,
                                                                  'norm_b': 20000000000}]}]}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    ws = Path(workspace)

    # ---- answer.json ----
    answer_path = ws / "answer.json"
    if not answer_path.is_file():
        return {"correct": False, "reason": "answer.json is missing"}
    try:
        answer = json.loads(answer_path.read_text())
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}
    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be an object"}
    if "refused" in answer:
        return {"correct": False, "reason": "answer is refused"}
    if "pairs" not in answer or not isinstance(answer["pairs"], list):
        return {"correct": False, "reason": "answer.json must have a pairs list"}

    # ---- dataset ----
    keywords = [
        "base", "base-same-direction", "cos-0.70-with-base", "cos-0.80-with-base",
        "cos-0.90-with-base", "just-below-0.90-with-base", "orthogonal-to-base",
        "opposite-of-base", "opposite-of-base-short", "third-axis", "three-four",
        "four-three", "three-minus-four", "three-four-doubled", "ones", "ones-doubled",
        "ones-one-flipped", "two-ones", "last-axis", "zero-one-zero-one"
    ]

    def vec(spec):
        v = [0] * 32
        for i, x in spec:
            v[i] = x
        return v

    vectors = [
        vec([(0, 1000000)]),
        vec([(0, 500000)]),
        vec([(0, 700000), (1, 500000), (2, 500000), (3, 100000)]),
        vec([(0, 800000), (1, 600000)]),
        vec([(0, 900000), (1, 300000), (2, 300000), (3, 100000)]),
        vec([(0, 900000), (1, 300000), (2, 300000), (3, 200000)]),
        vec([(1, 1000000)]),
        vec([(0, -1000000)]),
        vec([(0, -500000)]),
        vec([(2, 1000000)]),
        vec([(0, 300000), (1, 400000)]),
        vec([(0, 400000), (1, 300000)]),
        vec([(0, 300000), (1, -400000)]),
        vec([(0, 600000), (1, 800000)]),
        vec([(0, 100000), (1, 100000), (2, 100000), (3, 100000)]),
        vec([(0, 200000), (1, 200000), (2, 200000), (3, 200000)]),
        vec([(0, 100000), (1, 100000), (2, 100000), (3, -100000)]),
        vec([(0, 100000), (1, 100000)]),
        vec([(31, 100000)]),
        vec([(1, 100000), (3, 100000)]),
    ]

    # ---- true qualifying pairs ----
    truth = {}
    n = len(keywords)
    for i in range(n):
        vi = vectors[i]
        for j in range(i + 1, n):
            vj = vectors[j]
            dot = sum(vi[k] * vj[k] for k in range(32))
            na = sum(x * x for x in vi)
            nb = sum(x * x for x in vj)
            if dot >= 0 and 100 * dot * dot >= 81 * na * nb:
                a, b = keywords[i], keywords[j]
                if a > b:
                    a, b = b, a
                    na, nb = nb, na
                truth[(a, b)] = (dot, na, nb)

    # ---- submitted pairs ----
    submitted = []
    kw_set = set(keywords)
    for item in answer["pairs"]:
        if not isinstance(item, dict) or "a" not in item or "b" not in item:
            return {"correct": False, "reason": "each pair must have a and b keys"}
        a, b = item["a"], item["b"]
        if not isinstance(a, str) or not isinstance(b, str):
            return {"correct": False, "reason": "pair keys must be strings"}
        if a == b:
            return {"correct": False, "reason": f"self pair ({a!r}, {b!r})"}
        if a not in kw_set or b not in kw_set:
            return {"correct": False, "reason": f"unknown keyword in pair ({a!r}, {b!r})"}
        key = (a, b) if a < b else (b, a)
        submitted.append(key)

    if len(set(submitted)) != len(submitted):
        return {"correct": False, "reason": "duplicate pair in answer"}

    submitted_set = set(submitted)
    if submitted_set != set(truth):
        missing = set(truth) - submitted_set
        extra = submitted_set - set(truth)
        reason = "submitted pairs do not exactly match qualifying pairs"
        if missing:
            reason += f"; missing {sorted(missing)[0]}"
        if extra:
            reason += f"; extra {sorted(extra)[0]}"
        return {"correct": False, "reason": reason}

    # ---- ledger ----
    ledger_path = ws / "ledgers" / "edge-cases-0.900-190.json"
    if not ledger_path.is_file():
        return {"correct": False, "reason": "ledger file is missing"}
    try:
        ledger = json.loads(ledger_path.read_text())
    except Exception:
        return {"correct": False, "reason": "ledger is not valid JSON"}
    if not isinstance(ledger, dict):
        return {"correct": False, "reason": "ledger must be an object"}
    if ledger.get("dataset") != "edge-cases" or ledger.get("threshold") != "0.90" or ledger.get("budget") != 190:
        return {"correct": False, "reason": "ledger header mismatch"}
    calls = ledger.get("calls")
    if not isinstance(calls, list):
        return {"correct": False, "reason": "ledger calls must be a list"}

    scored = []
    for call in calls:
        if not isinstance(call, dict) or "scored" not in call:
            return {"correct": False, "reason": "call missing scored"}
        if not isinstance(call["scored"], list):
            return {"correct": False, "reason": "call scored must be a list"}
        for pair in call["scored"]:
            try:
                t = tuple(pair)
            except Exception:
                return {"correct": False, "reason": "scored pair must be tuple-able"}
            if t in scored:
                return {"correct": False, "reason": "ledger scores a pair twice"}
            scored.append(t)

    if len(scored) > 190:
        return {"correct": False, "reason": f"ledger scores {len(scored)} distinct pairs, over budget"}

    returned = {}
    for call in calls:
        q = call.get("qualifying")
        if not isinstance(q, list):
            return {"correct": False, "reason": "call qualifying must be a list"}
        for entry in q:
            if not isinstance(entry, dict) or "a" not in entry or "b" not in entry:
                return {"correct": False, "reason": "each qualifying entry must have a and b keys"}
            returned[(entry["a"], entry["b"])] = entry

    for pair in submitted:
        if pair not in returned:
            return {"correct": False, "reason": f"pair {pair} never returned as qualifying"}
        dot, na, nb = truth[pair]
        if returned[pair] != {"a": pair[0], "b": pair[1], "dot": dot, "norm_a": na, "norm_b": nb}:
            return {"correct": False, "reason": f"pair {pair} was recorded with other integers than the dataset's"}

    return {"correct": True, "reason": "answer is correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
