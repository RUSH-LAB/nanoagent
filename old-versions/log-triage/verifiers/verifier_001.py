"""Use case 001 of log-triage: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/log-triage/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'case': 'edge-proxy',
 'fault': 'bad-config',
 'evidence': '2026-03-14 16:45:00 ERROR edge: unknown directive "proxy_pas" in /etc/edge/proxy.conf:42'}


def check(run):
    workspace = Path(run) / "workspace"
    expected = EXPECTED

    log_lines = [
        "2026-03-14 16:45:00 INFO  edge: reloading configuration",
        '2026-03-14 16:45:00 ERROR edge: unknown directive "proxy_pas" in /etc/edge/proxy.conf:42',
        "2026-03-14 16:45:00 ERROR edge: configuration reload failed, keeping previous generation",
        "2026-03-14 16:45:09 WARN  edge: no upstream defined for route /v2/orders, refusing connection",
        "2026-03-14 16:45:10 WARN  edge: connection to 10.2.0.14:8080 refused",
        "2026-03-14 16:45:12 WARN  edge: connection to 10.2.0.14:8080 refused",
        "2026-03-14 16:45:30 WARN  edge: health probe for /v2/orders timed out after 10s",
        "2026-03-14 16:46:00 ERROR edge: 418 requests to /v2/orders failed since reload",
    ]

    accepted_evidence = {
        expected["evidence"],
        "2026-03-14 16:45:00 ERROR edge: configuration reload failed, keeping previous generation",
    }

    def shortened(line, room=60):
        line = line.strip()
        if len(line) <= room:
            return line
        return line[: room - 1] + "..."

    path = Path(workspace) / "answer.json"
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except UnicodeDecodeError as exc:
        return {"correct": False, "reason": f"answer.json is not valid UTF-8: {exc}"}
    except OSError as exc:
        return {"correct": False, "reason": f"could not read answer.json: {exc}"}

    try:
        answer = json.loads(raw)
    except json.JSONDecodeError as exc:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {exc}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "the answer refused the task"}

    if "case" not in answer:
        return {"correct": False, "reason": "the finding does not specify a case"}
    if answer["case"] != expected["case"]:
        return {
            "correct": False,
            "reason": f"the finding is for {answer['case']}, not {expected['case']}",
        }

    if "fault" not in answer:
        return {"correct": False, "reason": "the finding does not name a fault"}
    if not isinstance(answer["fault"], str):
        return {"correct": False, "reason": "the finding's fault must be a string"}
    if answer["fault"] != expected["fault"]:
        return {
            "correct": False,
            "reason": f"the log shows {expected['fault']}, not {answer['fault']}",
        }

    if "evidence" not in answer:
        return {"correct": False, "reason": "the finding must cite the line that shows the fault"}
    if not isinstance(answer["evidence"], str) or not answer["evidence"].strip():
        return {"correct": False, "reason": "the finding must cite the line that shows the fault"}

    cited = answer["evidence"].strip()
    stripped_log = {line.strip() for line in log_lines}
    stripped_accepted = {line.strip() for line in accepted_evidence}

    if cited not in stripped_log:
        return {
            "correct": False,
            "reason": f"{expected['fault']} is right, but the line cited is not in the log: {shortened(cited)}",
        }

    if cited not in stripped_accepted:
        return {
            "correct": False,
            "reason": f"{expected['fault']} is right, but {shortened(cited)} is not what shows it",
        }

    return {
        "correct": True,
        "reason": f"the log shows {expected['fault']}, and the line cited shows it",
    }


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
