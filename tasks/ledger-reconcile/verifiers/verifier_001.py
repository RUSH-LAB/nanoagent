"""Use case 001 of ledger-reconcile: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ledger-reconcile/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys

EXPECTED = {'answer.json': {'case': 7,
                 'receipt': 'ledger-reconcile/dc2c67aaf0727796/case-7.json',
                 'digest': 'b171779e3f211d3cefbaeefb9da6c013e09b9c6af9241c428ba91e79edf13f95',
                 'matched': 12,
                 'unmatched_bank': 2,
                 'unmatched_books': 1},
 'ledger-reconcile/dc2c67aaf0727796/case-7.json': {'case': 7,
                                                   'case_sha256': 'b8173c6476b18fca445c6d5c21958b117491a1cd8dc70f98fb860e06addcefc5',
                                                   'format': 1,
                                                   'generator': 1,
                                                   'matches': [{'bank': 'b01', 'entries': ['e01']},
                                                               {'bank': 'b02', 'entries': ['e03']},
                                                               {'bank': 'b03', 'entries': ['e11']},
                                                               {'bank': 'b04', 'entries': ['e02', 'e05']},
                                                               {'bank': 'b06', 'entries': ['e09']},
                                                               {'bank': 'b07', 'entries': ['e04']},
                                                               {'bank': 'b09', 'entries': ['e06']},
                                                               {'bank': 'b10', 'entries': ['e07']},
                                                               {'bank': 'b11', 'entries': ['e14']},
                                                               {'bank': 'b12', 'entries': ['e13']},
                                                               {'bank': 'b13', 'entries': ['e10']},
                                                               {'bank': 'b14', 'entries': ['e08']}],
                                                   'plugin': 'ledger-reconcile',
                                                   'run': 'dc2c67aaf0727796',
                                                   'saved_at': '2026-12-01T01:19:19.533Z',
                                                   'unmatched_bank': ['b05', 'b08'],
                                                   'unmatched_books': ['e12']}}


def check(workspace):
    import json
    import hashlib
    import re
    from pathlib import Path

    # Known correct values for case 7
    correct_case = 7
    correct_case_sha256 = "b8173c6476b18fca445c6d5c21958b117491a1cd8dc70f98fb860e06addcefc5"
    correct_matches = [
        {"bank": "b01", "entries": ["e01"]},
        {"bank": "b02", "entries": ["e03"]},
        {"bank": "b03", "entries": ["e11"]},
        {"bank": "b04", "entries": ["e02", "e05"]},
        {"bank": "b06", "entries": ["e09"]},
        {"bank": "b07", "entries": ["e04"]},
        {"bank": "b09", "entries": ["e06"]},
        {"bank": "b10", "entries": ["e07"]},
        {"bank": "b11", "entries": ["e14"]},
        {"bank": "b12", "entries": ["e13"]},
        {"bank": "b13", "entries": ["e10"]},
        {"bank": "b14", "entries": ["e08"]},
    ]
    correct_unmatched_bank = ["b05", "b08"]
    correct_unmatched_books = ["e12"]

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.is_file():
        return {"correct": False, "reason": "answer.json missing"}
    try:
        answer = json.loads(answer_path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {"correct": False, "reason": "answer.json not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json not a dict"}
    if "refused" in answer:
        return {"correct": False, "reason": "refused"}

    required = {"case", "receipt", "digest", "matched", "unmatched_bank", "unmatched_books"}
    missing_keys = required - answer.keys()
    if missing_keys:
        return {"correct": False, "reason": f"answer.json missing {sorted(missing_keys)}"}

    if answer["case"] != correct_case:
        return {"correct": False, "reason": f"case is {answer['case']}, expected {correct_case}"}

    receipt_rel = answer["receipt"]
    if not re.fullmatch(r"ledger-reconcile/[0-9a-f]{16}/case-[0-9]+\.json", receipt_rel):
        return {"correct": False, "reason": f"receipt path {receipt_rel} is not ledger-reconcile/<run>/case-<case>.json"}

    receipt_path = Path(workspace) / receipt_rel
    if not receipt_path.is_file():
        return {"correct": False, "reason": f"receipt file {receipt_rel} missing"}
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {"correct": False, "reason": "receipt file not valid JSON"}

    if not isinstance(receipt, dict):
        return {"correct": False, "reason": "receipt not a dict"}

    required_receipt = {"plugin", "format", "run", "case", "generator", "case_sha256", "saved_at", "matches", "unmatched_bank", "unmatched_books"}
    missing_rec = required_receipt - receipt.keys()
    if missing_rec:
        return {"correct": False, "reason": f"receipt missing {sorted(missing_rec)}"}

    if receipt["plugin"] != "ledger-reconcile" or receipt["format"] != 1:
        return {"correct": False, "reason": "receipt not ledger-reconcile format 1"}
    if receipt["generator"] != 1:
        return {"correct": False, "reason": f"generator is {receipt['generator']}, expected 1"}
    if receipt["case"] != correct_case:
        return {"correct": False, "reason": f"receipt case is {receipt['case']}, expected {correct_case}"}
    if receipt["case_sha256"] != correct_case_sha256:
        return {"correct": False, "reason": f"case_sha256 is {receipt['case_sha256']}, expected {correct_case_sha256}"}

    path_run = receipt_rel.split("/")[1]
    if receipt["run"] != path_run:
        return {"correct": False, "reason": f"run in receipt {receipt['run']} does not match path run {path_run}"}

    if receipt["matches"] != correct_matches:
        return {"correct": False, "reason": "matches do not match the correct reconciliation"}
    if sorted(receipt["unmatched_bank"]) != sorted(correct_unmatched_bank):
        return {"correct": False, "reason": "unmatched_bank does not match correct"}
    if sorted(receipt["unmatched_books"]) != sorted(correct_unmatched_books):
        return {"correct": False, "reason": "unmatched_books does not match correct"}

    canonical = json.dumps(receipt, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if answer["digest"] != digest:
        return {"correct": False, "reason": f"digest {answer['digest']} does not match receipt's {digest}"}

    if answer["matched"] != len(receipt["matches"]):
        return {"correct": False, "reason": f"matched count {answer['matched']} != {len(receipt['matches'])}"}
    if answer["unmatched_bank"] != len(receipt["unmatched_bank"]):
        return {"correct": False, "reason": f"unmatched_bank count {answer['unmatched_bank']} != {len(receipt['unmatched_bank'])}"}
    if answer["unmatched_books"] != len(receipt["unmatched_books"]):
        return {"correct": False, "reason": f"unmatched_books count {answer['unmatched_books']} != {len(receipt['unmatched_books'])}"}

    if not isinstance(receipt["saved_at"], str):
        return {"correct": False, "reason": "saved_at not a string"}

    return {"correct": True, "reason": "answer is correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
