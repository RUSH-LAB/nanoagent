"""Use case 001 of dependency-ordering: are the files in a run's workspace right? Standard-library Python.

    python3 tasks/dependency-ordering/verifiers/verifier_001.py <run folder>

The case has several correct answers: any order that puts every job after its prerequisites, saved in a
report whose path names the SHA-256 of its exact bytes. EXPECTED is one of them. check accepts an
answer.json with exactly the fields plan, path, digest and count, whose digest is 64 lowercase hex
characters, whose path is reports/result-<digest>.json, whose report file hashes to that digest and holds
the plan website, status ordered and a valid topological order of the website plan, and whose count is
that order's length.
"""

import hashlib
import json
import sys
from pathlib import Path

EXPECTED = {
    "answer.json": {
        "plan": "website",
        "path": "reports/result-14300ae454c32e2629c8817b0f4d5942eee7a1b081f82cc4a630ad40be4bccd5.json",
        "digest": "14300ae454c32e2629c8817b0f4d5942eee7a1b081f82cc4a630ad40be4bccd5",
        "count": 8,
    },
    "reports/result-14300ae454c32e2629c8817b0f4d5942eee7a1b081f82cc4a630ad40be4bccd5.json": {
        "order": ["docs", "database", "design", "frontend", "backend", "security", "integration", "deploy"],
        "plan": "website",
        "status": "ordered",
    },
}


def check(run):
    workspace = Path(run) / "workspace"
    requires = {
        "design": set(),
        "database": set(),
        "backend": {"database"},
        "frontend": {"design"},
        "integration": {"backend", "frontend"},
        "security": {"backend"},
        "deploy": {"integration", "security"},
        "docs": set(),
    }
    root = Path(workspace)
    try:
        answer = json.loads((root / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != {"plan", "path", "digest", "count"}:
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not ['count', 'digest', 'path', 'plan']"}
    if answer["plan"] != "website":
        return {"correct": False, "reason": f"plan is {json.dumps(answer['plan'])}, not \"website\""}
    digest = answer["digest"]
    if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        return {"correct": False, "reason": f"digest {json.dumps(digest)} is not 64 lowercase hex characters"}
    if answer["path"] != f"reports/result-{digest}.json":
        return {"correct": False, "reason": f"path is {json.dumps(answer['path'])}, not \"reports/result-{digest}.json\""}
    report = root / answer["path"]
    if report.is_symlink() or (root / "reports").is_symlink() or not report.is_file():
        return {"correct": False, "reason": f"there is no report file {answer['path']}"}
    raw = report.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        return {"correct": False, "reason": "the report file's SHA-256 is not the digest"}
    try:
        saved = json.loads(raw.decode("utf-8"))
    except (UnicodeError, ValueError):
        return {"correct": False, "reason": "the report file is not JSON"}
    if not isinstance(saved, dict) or saved.get("plan") != "website":
        return {"correct": False, "reason": "the report's plan is not \"website\""}
    order = saved.get("order")
    if not isinstance(order, list) or any(not isinstance(job, str) for job in order):
        return {"correct": False, "reason": "the report's order is not a list of job names"}
    if saved.get("status") != "ordered":
        return {"correct": False, "reason": f"the report's status is {json.dumps(saved.get('status'))}, not \"ordered\""}
    if isinstance(answer["count"], bool) or answer["count"] != len(order):
        return {"correct": False, "reason": f"count is {json.dumps(answer['count'])}, not the order's {len(order)} jobs"}
    if len(set(order)) != len(order) or set(order) != set(requires):
        return {"correct": False, "reason": "the report's order does not list every job of the plan exactly once"}
    done = set()
    for job in order:
        if not requires[job] <= done:
            return {"correct": False, "reason": f"{job} comes before its prerequisites {sorted(requires[job] - done)}"}
        done.add(job)
    return {"correct": True, "reason": "a valid topological order, saved under its digest"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
