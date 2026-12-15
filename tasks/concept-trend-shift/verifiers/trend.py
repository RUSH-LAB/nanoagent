"""What every concept-trend-shift verifier checks: the final reply's last <answer> block holds "Papers: E, L", the
earlier and later periods' paper totals, then one "concept: +x.xx" line per listed concept in ranking order, or
"none", as SKILL.md states. The answer is computed from the case's own .bib files and concepts.jsonl."""

import json
import re
from fractions import Fraction
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases"
ENTRY = re.compile(r"^@(\w+)\{", re.M)
URL = re.compile(r'^\s*url\s*=\s*"https://aclanthology\.org/([^/"]+)/?"', re.M)
YEAR = re.compile(r'^\s*year\s*=\s*"(\d{4})"', re.M)


def load(folder):
    """Each paper's year by Anthology ID (front matter, @proceedings, left out) and each concept's tagged IDs."""
    years = {}
    for bib in sorted(Path(folder).glob("*.bib")):
        text = bib.read_text(encoding="utf-8")
        starts = [match.start() for match in ENTRY.finditer(text)] + [len(text)]
        for start, end in zip(starts, starts[1:]):
            entry = text[start:end]
            kind = ENTRY.match(entry).group(1).lower()
            if kind == "proceedings":
                continue
            if kind not in ("inproceedings", "article"):
                raise ValueError(f"{bib.name}: unexpected @{kind} entry")
            years[URL.search(entry).group(1)] = int(YEAR.search(entry).group(1))
    lines = (Path(folder) / "concepts.jsonl").read_text(encoding="utf-8").splitlines()
    concepts = {row["concept"]: set(row["papers"]) for row in map(json.loads, filter(str.strip, lines))}
    return years, concepts


def points(change):
    """A change (a Fraction of 1) in percentage points with its sign and 2 decimals, halves away from zero."""
    hundredths = abs(change) * 10000
    rounded = int(hundredths + Fraction(1, 2))
    return f"{'-' if change < 0 else '+'}{rounded // 100}.{rounded % 100:02d}"


def shift(folder, earlier, later, direction, k, fewest=10):
    """(earlier total, later total, [(concept, exact change)] listed in ranking order) for periods given as
    (first year, last year), direction "grew" or "shrank"."""
    years, concepts = load(folder)
    early = {paper for paper, year in years.items() if earlier[0] <= year <= earlier[1]}
    late = {paper for paper, year in years.items() if later[0] <= year <= later[1]}
    changes = []
    for concept, tagged in concepts.items():
        if len(tagged & early) + len(tagged & late) < fewest:
            continue
        change = Fraction(len(tagged & late), len(late)) - Fraction(len(tagged & early), len(early))
        if (change > 0) if direction == "grew" else (change < 0):
            changes.append((concept, change))
    changes.sort(key=lambda item: (-item[1] if direction == "grew" else item[1], item[0]))
    return len(early), len(late), changes[:k]


def answer(folder, *settings, **options):
    """EXPECTED: "Papers: E, L", then one "concept: +x.xx" line per listed concept, or "none"."""
    early, late, listed = shift(folder, *settings, **options)
    return [f"Papers: {early}, {late}", *([f"{concept}: {points(change)}" for concept, change in listed] or ["none"])]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, folder, *settings, **options):
    """Whether the answer's lines are exactly the totals and the listed concepts, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(folder, *settings, **options)
    got = [re.sub(r"\s*:\s*", ": ", re.sub(r"\s*,\s*", ", ", " ".join(line.split())), count=1) for line in lines]
    if got[:1] != want[:1]:
        return {"correct": False, "reason": f"the first line is {got[:1]!r}, not {want[:1]!r}"}
    for index, (have, need) in enumerate(zip(got[1:], want[1:]), start=2):
        if have != need:
            return {"correct": False, "reason": f"line {index} is {have!r}, not {need!r}; the answer is {want!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(want)}; the answer is {want!r}"}
    return {"correct": True, "reason": f"the answer is exactly {want!r}"}
