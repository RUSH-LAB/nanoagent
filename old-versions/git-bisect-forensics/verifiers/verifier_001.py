"""Use case 001 of git-bisect-forensics: is the bisect in a workspace right and proven by its receipts?
Standard-library Python.

    python3 tasks/git-bisect-forensics/verifiers/verifier_001.py <run folder>

The case has many correct answers: any run id, and any test calls within the budget that prove the answer.
EXPECTED is one of them. check judges by the task's rules, as the plugin's verifier does: the latest run's
receipt chain is intact, every recorded status is the commit's true one, at most 3 calls test at most 21
commits, answer.json names the first bad commit, the newest good commit before it and the skip commits
between them, and the receipts show each of them tested so.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'repo': 'csvsum',
                 'first_bad': '6a48b25dc0',
                 'last_good': '9ffaa754d8',
                 'skipped_between': []},
 'bisect/4975a76c96a9d490/receipts.jsonl': [{'call': 1,
                                             'history_sha256': 'f431b700ba3135a1377e71be167307753200c9dc468a12da9b80ce9f3411c414',
                                             'prev': '',
                                             'repo': 'csvsum',
                                             'results': [{'id': '9ffaa754d8',
                                                          'position': 16,
                                                          'status': 'good'},
                                                         {'id': '6a48b25dc0',
                                                          'position': 17,
                                                          'status': 'bad'}],
                                             'run': '4975a76c96a9d490',
                                             'sha256': 'b8108899b323be3b43e1d0e2aee70552d64befa0e8853fadc1ea7b527b9e5954'}],
 'bisect/runs.jsonl': [{'repo': 'csvsum', 'run': '4975a76c96a9d490'}]}


def check(run):
    workspace = Path(run) / "workspace"
    import hashlib

    repo = "csvsum"
    history_sha256 = "f431b700ba3135a1377e71be167307753200c9dc468a12da9b80ce9f3411c414"
    ids = [
        "001f97c2b7", "469cc1bad4", "38b6ca7dc1", "4c1d75641a", "e9c0d92bad", "8e2bb37458", "cbae0fa5ca",
        "6c707d1449", "9f5a901e75", "0b7e6383c1", "55c7e6b378", "6a08129242", "2ad96bba76", "3f6a8c7b90",
        "9df36f21d7", "9ffaa754d8", "6a48b25dc0", "14de28d325", "8720c7ae4c", "d2cc1da894", "ea9032bd8a",
        "9c1b6d3d14", "48825a96c7", "6b3e81e1fd", "d654743961", "baf3818c53", "304d3cc6f1", "763121ce89",
        "08b818c0a1", "92933979c7", "8935f03635", "a428345cc9", "fd3e4b0e88",
    ]
    statuses = ["good"] * 16 + ["bad"] * 17
    first = statuses.index("bad")
    last = max(p for p in range(first) if statuses[p] == "good")
    right = {
        "repo": repo,
        "first_bad": ids[first],
        "last_good": ids[last],
        "skipped_between": [ids[p] for p in range(last + 1, first) if statuses[p] == "skip"],
    }
    root = Path(workspace)
    try:
        answer = json.loads((root / "answer.json").read_text())
        runs = (root / "bisect" / "runs.jsonl").read_text().splitlines()
        if not runs:
            return {"correct": False, "reason": "bisect/runs.jsonl names no run"}
        latest = json.loads(runs[-1])
        if latest.get("repo") != repo:
            return {"correct": False, "reason": f"the latest run is for {latest.get('repo')}, not {repo}"}
        run = latest["run"]
        path = root / "bisect" / str(run) / "receipts.jsonl"
        lines = [json.loads(line) for line in path.read_text().splitlines()] if path.is_file() else []
        if not lines:
            return {"correct": False, "reason": f"run {run} has no receipts"}
        previous = ""
        for number, line in enumerate(lines, start=1):
            body = dict(line)
            digest = body.pop("sha256", None)
            if digest != hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest():
                return {"correct": False, "reason": f"receipt {number} does not match its own sha256"}
            if body.get("prev") != previous:
                return {"correct": False, "reason": f"receipt {number}'s prev is not receipt {number - 1}'s sha256"}
            if body.get("call") != number or body.get("run") != run or body.get("repo") != repo:
                return {"correct": False, "reason": f"receipt {number} is not call {number} of run {run} for {repo}"}
            previous = digest
        for line in lines:
            if line.get("history_sha256") != history_sha256:
                return {"correct": False, "reason": f"call {line['call']} names another history_sha256"}
            for item in line["results"]:
                position = item["position"]
                if not 1 <= position <= len(ids) or ids[position - 1] != item["id"]:
                    return {"correct": False, "reason": f"call {line['call']} names {item['id']} at position {position}"}
                if statuses[position - 1] != item["status"]:
                    return {"correct": False, "reason": f"call {line['call']} records position {position} {item['status']}, not {statuses[position - 1]}"}
        if not isinstance(answer, dict) or set(answer) != set(right):
            return {"correct": False, "reason": f"answer.json must hold exactly the fields {sorted(right)}"}
        named = [answer["first_bad"], answer["last_good"], *answer["skipped_between"]]
        if answer["repo"] != repo or any(commit not in ids for commit in named) or len(set(named)) != len(named):
            return {"correct": False, "reason": "answer.json names another repo, a commit not in the history, or a commit twice"}
        tested = sum(len(line["results"]) for line in lines)
        if len(lines) > 3 or tested > 21:
            return {"correct": False, "reason": f"{len(lines)} calls testing {tested} commits; at most 3 calls and 21 commits"}
        for field in ("first_bad", "last_good", "skipped_between"):
            if answer[field] != right[field]:
                return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not {json.dumps(right[field])}"}
        seen = {item["id"]: item["status"] for line in lines for item in line["results"]}
        if seen.get(answer["first_bad"]) != "bad":
            return {"correct": False, "reason": "first_bad was never recorded tested bad"}
        if seen.get(answer["last_good"]) != "good":
            return {"correct": False, "reason": "last_good was never recorded tested good"}
        if any(seen.get(ids[p]) != "skip" for p in range(last + 1, first)):
            return {"correct": False, "reason": "a commit between last_good and first_bad was never recorded tested skip"}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return {"correct": False, "reason": f"the files are malformed: {type(error).__name__}: {error}"}
    return {"correct": True, "reason": "the answer is right and its receipts prove it"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
