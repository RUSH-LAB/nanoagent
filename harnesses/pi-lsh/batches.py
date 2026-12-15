"""MinHash candidate generation within each question. Every distinct answer stays visible."""

import json
import re
from hashlib import blake2b
from pathlib import Path

from rpc import serve


def bands(words):
    hashes = [blake2b(word.encode(), digest_size=64).digest() for word in words]
    minima = [min(row[i:i+2] for row in hashes) for i in range(0, 64, 2)]
    return [(i, minima[i], minima[i+1]) for i in range(0, 32, 2)]


def group(responses):
    buckets, groups, vocabulary = {}, [], []
    for response in responses:
        words = set(re.findall(r"\w+", response["text"].casefold()))
        keys = bands(words) if words else []
        candidates = {index for key in keys for index in buckets.get(key, [])}
        matches = [(len(words & vocabulary[i]) / len(words | vocabulary[i]), -i) for i in candidates]
        similarity, negative = max(matches, default=(0, 0))
        if similarity >= 0.15:
            groups[-negative].append(response)
        else:
            for key in keys:
                buckets.setdefault(key, []).append(len(groups))
            vocabulary.append(words)
            groups.append([response])
    return groups


def packet():
    questions = json.loads(Path("papers.json").read_text())
    for question in questions:
        responses = question.pop("responses")
        question["output_order"] = [item["id"] for item in responses]
        question["batches"] = group(responses)
    return json.dumps(questions, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    serve(packet, "Read papers.json grouped by wording within each question, preserving full answers, rubrics and original ID order.", {}, [])
