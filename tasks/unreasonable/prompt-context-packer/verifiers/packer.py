"""What every prompt-context-packer verifier checks: the prompt file prompts/<query>-<level>.md is exactly the
template with the best selection of the case's retrieved examples, in order, and the final reply's last <answer>
block names them and the file's token count, as SKILL.md states. The rules are the student's
(submissions/prompt-context-packer/src/plugin/prompting.py, render; packer.py, best_selection)."""

import itertools
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
TOKEN = re.compile(r"\w+|[^\w\s]")
SYSTEM = {
    "beginner": ("You are a patient teaching assistant. The student is a beginner: use plain words, define every "
                 "technical term, and walk through one small example input."),
    "intermediate": ("You are a teaching assistant. The student is intermediate: explain the control flow, name the data "
                     "structures used, and give the time complexity informally."),
    "advanced": ("You are a teaching assistant. The student is advanced: be concise, give the algorithm, its time and "
                 "space complexity in Big-O, and its edge cases."),
}
RULES = ("Similar examples from the course bank follow the student's code. Use them only for patterns and "
         "terminology; they are not the student's code.")
REQUEST = "# Request\nExplain the student's code with the sections What it does, How it works, Key concepts and Watch out for."
HEADING = re.compile(r"^### Example (\d+): (\S+) \(similarity \d\.\d{3}\)\s*$", re.MULTILINE)


def count(text):
    return len(TOKEN.findall(text))


def block(index, candidate):
    return (f"### Example {index}: {candidate['example_id']} (similarity {candidate['similarity']:.3f})\n"
            f"Task: {candidate['description'].strip()}\n```python\n{candidate['code'].strip()}\n```")


def render(level, code, chosen):
    parts = [f"# System\n{SYSTEM[level]}\n{RULES}", f"# Student's code\n```python\n{code.strip()}\n```",
             "# Similar examples (reference only)", *[block(i, c) for i, c in enumerate(chosen, 1)], REQUEST]
    return "\n\n".join(parts) + "\n"


def best(case, query, level, budget, floor):
    """EXPECTED: the answer's lines and the prompt file, for the allowed selection with the largest similarity sum,
    in thousandths, within the budget (exhaustive); there must be exactly one such selection."""
    retrieved = json.loads((FILES / case / "retrieved.json").read_text(encoding="utf-8"))
    room = budget - count(render(level, retrieved["student_code"], []))
    allowed = [(c, count(block(1, c))) for c in retrieved["candidates"] if c["similarity"] >= floor]
    fits = [subset for size in range(len(allowed) + 1) for subset in itertools.combinations(allowed, size)
            if sum(tokens for _, tokens in subset) <= room]
    value = max(sum(round(c["similarity"] * 1000) for c, _ in subset) for subset in fits)
    winners = [subset for subset in fits if sum(round(c["similarity"] * 1000) for c, _ in subset) == value]
    if len(winners) != 1:
        raise ValueError(f"case {case}: {len(winners)} selections share the best similarity sum")
    chosen = sorted((c for c, _ in winners[0]), key=lambda c: (-c["similarity"], c["example_id"]))
    text = render(level, retrieved["student_code"], chosen)
    lines = [f"Examples: {', '.join(c['example_id'] for c in chosen) or 'none'}", f"Tokens: {count(text)}"]
    return {"answer": lines, "files": {f"prompts/{query}-{level}.md": text}}


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_packed(run, expected):
    """Whether the answer's lines and the prompt file are exactly the expected ones."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in lines]
    if got != expected["answer"]:
        return {"correct": False, "reason": f"the answer is {got!r}, not {expected['answer']!r}"}
    for name, want in expected["files"].items():
        path = Path(run) / "workspace" / name
        if not path.is_file():
            return {"correct": False, "reason": f"no prompt file {name}"}
        text = path.read_text(encoding="utf-8")
        if text != want:
            have = [example for _, example in HEADING.findall(text)]
            return {"correct": False, "reason": f"{name} ({count(text)} tokens, examples {have}) is not the prompt "
                                                f"the template gives ({count(want)} tokens): {want!r}"}
    return {"correct": True, "reason": f"the answer is {expected['answer']!r} and the prompt file is exact"}
