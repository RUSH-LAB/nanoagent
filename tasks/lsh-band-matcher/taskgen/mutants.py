"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/lsh-band-matcher/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import json
import sys
from unittest import mock

sys.path.insert(0, ".")
import bands  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}
LAYOUT = {"001": (32, 4), "002": (16, 8), "003": (8, 16), "004": (64, 2), "005": (32, 4)}
ORIGINAL = bands.match_bands


def run(n):
    importlib.reload(importlib.import_module("candidates"))
    return importlib.reload(importlib.import_module(f"verifier_{n}")).EXPECTED


def interleaved(signature, b, r):
    return [bands.bucket_id(j, signature[j::b][:r]) for j in range(b)]


def skip_short(given, workspace):
    width = given.bands * given.rows
    return ORIGINAL(type(given)([d for d in given.documents if len(d.signature) == width], given.query, given.bands,
                                given.rows), workspace)


def by_id(given, workspace):
    found = ORIGINAL(given, workspace)
    found.pairs.sort(key=lambda pair: pair.doc_id)
    return found


def similarity(n, threshold=0.5):
    lines = [json.loads(t) for t in open(f"../use-cases/files/{n}/signatures.jsonl")]
    query = lines[0]["minhash"]
    return [line["doc_id"] for line in lines[1:]
            if sum(a == b for a, b in zip(line["minhash"], query)) / len(query) >= threshold]


failed = False
for name, target, new in (("bands taken as every b-th value", "bucket_ids", interleaved),
                          ("a short signature skipped", "match_bands", skip_short),
                          ("candidates sorted by id only", "match_bands", by_id)):
    with mock.patch.object(bands, target, new):
        wrong = [n for n in CASES if run(n) != RIGHT[n]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
wrong = [n for n in CASES if not RIGHT[n][0].startswith("Error")
         and sorted(similarity(n)) != sorted(line.split(":")[0] for line in RIGHT[n])]
print(f"estimated similarity of at least 0.5 instead of bands: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
