"""What every lsh-minhash-signer verifier shares: the case's shingles.json, the student's MinHash
(verifier/minhash.py: sha_int and expected_signature, copied below), and the reply's lines checked."""

import hashlib
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
PRIME = 2**61 - 1


def sha_int(text):
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)


def expected_signature(shingles, num_hashes, seed):
    codes = sorted({sha_int(shingle) % PRIME for shingle in shingles})
    signature = []
    for index in range(num_hashes):
        a = sha_int(f"a:{seed}:{index}") % (PRIME - 1) + 1
        b = sha_int(f"b:{seed}:{index}") % PRIME
        signature.append(min((a * code + b) % PRIME for code in codes))
    return signature


def answer(case, num_hashes, seed):
    shingles = json.loads((FILES / case / "shingles.json").read_text(encoding="utf-8"))
    signature = expected_signature(shingles, num_hashes, seed)
    return [f"Distinct shingles: {len(set(shingles))}", *(f"h{index}: {value}" for index, value in enumerate(signature))]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": f"the answer's {len(expected)} lines are right"}
