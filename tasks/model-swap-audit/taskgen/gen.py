"""Writes model-swap-audit's use cases and verifiers (files from the old version, built by the student's generator;
case 002's log, once pasted in its prompt, becomes a file), checks EXPECTED against the student's labels, and that
no case is degenerate.

python3 gen.py <task folder>
"""

import json
import re
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import audit as solver  # noqa: E402
from audit import FILES, audit  # noqa: E402

old = task.parent.parent / "old-versions/model-swap-audit"
TWO = re.findall(r"^\{.*\}$", json.loads((old / "use-cases/002.json").read_text())["prompt"], re.M)
(FILES / "002" / "api_log.jsonl").write_text("".join(line + "\n" for line in TWO))

PROMPTS = {
    "001": "Our provider says every call in api_log.jsonl was served by the model it names. references.json has the"
           " known models' exact temperature-0 outputs on our probe prompts. Check each call and write the verdicts to"
           " audit.csv. A few outputs look a bit off to me.",
    "002": "Can you audit the calls in api_log.jsonl against references.json and save audit.csv? Some of them claim"
           " helios-405b, which isn't one of our benchmarked models.",
    "003": "audit api_log.jsonl vs references.json and save it as audit.csv. heads up, not all of these were run at temp 0",
    "004": "I'm auditing a reseller. Probe references are in references.json, their call log is api_log.jsonl. For each"
           " call I need genuine, swapped, unknown or unverifiable, and which known models it matches. Put it in"
           " audit.csv please. (I noticed two of the models give the same answer on one probe.)",
    "005": "Here's a bigger batch, 20 calls in api_log.jsonl, with references.json holding the reference outputs of the"
           " four models we know. I need the full audit as audit.csv.",
}
for case, prompt in PROMPTS.items():
    files = {n: f"use-cases/files/{case}/{n}" for n in ("references.json", "api_log.jsonl")}
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of model-swap-audit: every call\'s verdict in audit.csv."""\n\n'
        "from audit import audit, check_file\n\n"
        f'EXPECTED = {{"audit.csv": audit("{case}")}}\n\n\n'
        "def check(run):\n    return check_file(run, EXPECTED)\n")
    # The old verifiers' rows were the student's generator labels.
    labels = re.search(r"EXPECTED = (\[.*?\n\])", (old / f"verifiers/verifier_{case}.py").read_text(), re.S)[1]
    want = eval(labels)
    assert solver.rows(audit(case)) == want, case
    print(case, "matches the student's labels:", [row[1] for row in want[1:]])

right = {case: audit(case) for case in PROMPTS}


def changes(label, mistake):
    found = []
    for case in PROMPTS:
        saved = json.loads, solver.json.loads
        try:
            got = mistake(case)
        finally:
            solver.json.loads = saved[1]
        if got != right[case]:
            found.append(case)
    assert found, label
    print(f"{label}: changes cases {found}")


def patched_calls(change):
    """audit() with every log call changed as a mistaken reader would see it."""
    def run(case):
        real = json.loads

        def loads(text):
            value = real(text)
            return change(value) if "call_id" in value else value
        solver.json.loads = loads
        return audit(case)
    return run


changes("outputs compared after strip()", patched_calls(lambda c: {**c, "output": c["output"].strip()}))
changes("temperature ignored", patched_calls(lambda c: {**c, "temperature": 0}))
def unlisted_unknown(case):
    """A call claiming a model outside the known set called unknown instead of swapped."""
    models = json.loads((FILES / case / "references.json").read_text())["models"]
    text = audit(case)
    for line in (FILES / case / "api_log.jsonl").read_text().splitlines():
        call = json.loads(line)
        if call["model"] not in models and f"{call['call_id']},swapped," in text:
            text = text.replace(f"{call['call_id']},swapped,", f"{call['call_id']},unknown,")
    return text


changes("unlisted claimed model called unknown", unlisted_unknown)


def closest(case):
    """unknown calls named after the reference closest in length."""
    known = json.loads((FILES / case / "references.json").read_text())
    text = audit(case)
    calls = [json.loads(line) for line in (FILES / case / "api_log.jsonl").read_text().splitlines() if line.strip()]
    for call in calls:
        if f"{call['call_id']},unknown," in text:
            refs = known["probes"][call["prompt_id"]]["reference_outputs"]
            near = min(refs, key=lambda m: abs(len(refs[m]) - len(call["output"])))
            text = text.replace(f"{call['call_id']},unknown,", f"{call['call_id']},swapped,{near}")
    return text


changes("unknown calls named after the closest model", closest)
