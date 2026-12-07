"""The shared solver and check of lsh-band-matcher: the pipeline's signature dump read into the submission's
MatchInput (the query is the line the person names, every other line an indexed document), matched by its
match_bands, written as the skill's answer lines."""

import json
import re
from pathlib import Path

from bands import match_bands
from contract import DocumentSignature, MatchInput

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def expected(case: str, dump: str, query_id: str, bands: int, rows: int) -> list[str]:
    lines = [json.loads(text) for text in (FILES / case / dump).read_text(encoding="utf-8").splitlines() if text.strip()]
    query = next(line["minhash"] for line in lines if line["doc_id"] == query_id)
    documents = [DocumentSignature(line["doc_id"], line["minhash"]) for line in lines if line["doc_id"] != query_id]
    try:
        found = match_bands(MatchInput(documents, query, bands, rows), None)
    except ValueError as error:
        name = str(error).split(" has ")[0]
        return [f"Error: {query_id if name == 'query' else name}"]
    return [f"{pair.doc_id}: bands {', '.join(map(str, pair.bands))}" for pair in found.pairs] or ["Candidates: none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_candidates(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every candidate, its shared bands and the order"}
