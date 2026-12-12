"""What every concept-gap-detection verifier checks: the final reply's last <answer> block holds one "a | b" line per
research gap, the two keywords in plain character order and the lines sorted, or only "none", as SKILL.md states.

The cases' works files are real OpenAlex records, fetched on 2026-12-12 from
https://api.openalex.org/works?filter=primary_location.source.id:<source>,publication_year:<year>
&select=id,doi,display_name,publication_year,keywords&sort=publication_date:asc,display_name:asc&per_page=200&page=<n>
every page, one work per line: EMNLP (source S4363608991) 2023 and 2024, 1123 and 1389 works, and ACL (source
S4393915740, "Proceedings of the conference - Association for Computational Linguistics. Meeting") 2023 and 2024,
1249 and 1035 works. Meanings are WordLlama's embeddings (wordllama 0.4.0.post1, its bundled l2_supercat 256-dimension
model, pinned with its wheels' hashes in env/uv.lock), computed on the CPU in the task's env/."""

import json
import re
from fractions import Fraction
from pathlib import Path

import numpy as np
import wordllama

CASES = Path(__file__).resolve().parent.parent / "use-cases"
MARGIN = 1e-3  # a cosine that decides a pair is at least this far from the setting, so every machine decides it alike
NON_ALNUM = re.compile(r"[^a-z0-9]+")


def keyword_papers(paths):
    """Each keyword's display_name and the set of ids of the works listing it, over all the files."""
    papers = {}
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            work = json.loads(line)
            for keyword in work["keywords"]:
                papers.setdefault(keyword["display_name"], set()).add(work["id"])
    return papers


def phrase(name):
    """A name's normalized words, space-padded: lowercase, every character outside a-z and 0-9 a space, and a word
    longer than 3 characters ending in "s", but not "ss", "us" or "is", without that "s"."""
    words = NON_ALNUM.sub(" ", name.lower()).split()
    stems = [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")) else w for w in words]
    return " " + " ".join(stems) + " "


def nested(a, b):
    """Whether one name's phrase occurs as whole words inside the other's, e.g. translation and machine translation."""
    return phrase(a) in phrase(b) or phrase(b) in phrase(a)


def answer(paths, min_papers, cosine, max_jaccard):
    """EXPECTED: one "a | b" line per gap, sorted, or ["none"]. Fails when a cosine that decides a pair is within
    MARGIN of the setting."""
    papers = keyword_papers(paths)
    names = sorted(name for name, ids in papers.items() if len(ids) >= min_papers)
    model = wordllama.WordLlama.load(cache_dir=Path(wordllama.__file__).parent, disable_download=True)
    vectors = model.embed(names).astype(np.float64)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    cosines = vectors @ vectors.T
    found = []
    for i, a in enumerate(names):
        for k in range(i + 1, len(names)):
            b = names[k]
            if nested(a, b) or Fraction(len(papers[a] & papers[b]), len(papers[a] | papers[b])) > Fraction(max_jaccard):
                continue
            if abs(cosines[i, k] - float(cosine)) < MARGIN:
                raise ValueError(f"the cosine of {a!r} and {b!r}, {cosines[i, k]}, is within {MARGIN} of {cosine}")
            if cosines[i, k] >= float(cosine):
                found.append(f"{a} | {b}")
    return sorted(found) or ["none"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, want):
    """Whether the answer's lines are exactly the gaps ``want``, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [re.sub(r"\s*\|\s*", " | ", " ".join(line.split())) for line in lines]
    extra = [line for line in got if line not in want]
    if extra:
        return {"correct": False, "reason": f"the answer lists {extra[0]!r}, which is not a gap; the gaps are {want!r}"}
    missing = [line for line in want if line not in got]
    if missing:
        return {"correct": False, "reason": f"the answer misses {missing[0]!r}; the gaps are {want!r}"}
    if got != want:
        return {"correct": False, "reason": f"the lines are not each once in sorted order: {got!r}, not {want!r}"}
    return {"correct": True, "reason": f"the answer is exactly the {len(want)} line(s) {want!r}"}
