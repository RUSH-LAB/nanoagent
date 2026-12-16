"""The tally of a case's transcripts by its marker sheet, as the skill's rules make it, and the check of an answer."""

import csv
import json
import re
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
TURN = re.compile(r"\[\d\d:\d\d:\d\d\] (\S+): (.*)")
# A transcriber note in parentheses, or a quote from an opening mark to the next closing one or the turn's end.
ASIDE = re.compile(r"\([^)]*\)?|[\"“][^\"”]*[\"”]?")
WORD = re.compile(r"(?:[^\W_]|')+")


def plain(text: str) -> str:
    return text.replace("’", "'").replace("‘", "'").lower()


def words(text: str) -> list[str]:
    found = (word.strip("'") for word in WORD.findall(plain(ASIDE.sub(" ", text))))
    return [word for word in found if word]


def accepts(alternative: str, word: str) -> bool:
    if alternative.startswith("*"):
        return len(word) > len(alternative) - 1 and word.endswith(alternative[1:])
    return word == alternative


def occurrences(turn: list[str], rows: list[tuple[list[list[str]], set[str]]]) -> int:
    """The occurrences of one marker, given as its rows (slots, not_after), in a turn's words."""
    spans = []
    for slots, not_after in rows:
        for at in range(len(turn) - len(slots) + 1):
            if all(any(accepts(alternative, word) for alternative in slot) for slot, word in zip(slots, turn[at:])):
                if at == 0 or turn[at - 1] not in not_after:
                    spans.append((at, at + len(slots)))
    count, end = 0, -1
    for start, stop in sorted(spans):
        if start >= end:
            count += 1
        end = max(end, stop)
    return count


def sheet(case: str, asked: list[str] | None) -> dict[str, list]:
    """The asked markers (every marker when None), in the sheet's order, each with its rows."""
    with open(CASES / case / "markers.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    markers: dict[str, list] = {}
    for row in rows:
        slots = [[plain(alternative) for alternative in slot.split("/")] for slot in row["pattern"].split()]
        not_after = {plain(word) for word in row["not_after"].split("/") if word.strip()}
        markers.setdefault(row["marker"].strip(), []).append((slots, not_after))
    assert asked is None or set(asked) <= set(markers), asked
    return {name: rows for name, rows in markers.items() if asked is None or name in asked}


def expected(case: str, threshold: int, asked: list[str] | None = None) -> list[str]:
    """The answer's lines: per file and speaker, per speaker, then the flagged speakers."""
    markers = sheet(case, asked)
    per_file: dict[tuple[str, str], int] = {}
    per_speaker: dict[str, dict[str, int]] = {}
    for path in sorted(path for path in (CASES / case).iterdir() if path.name != "markers.csv"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            speaker, text = TURN.fullmatch(line).groups()
            if speaker.startswith("INT"):
                continue
            turn = words(text)
            counts = per_speaker.setdefault(speaker, dict.fromkeys(markers, 0))
            per_file.setdefault((path.name, speaker), 0)
            for name, rows in markers.items():
                found = occurrences(turn, rows)
                counts[name] += found
                per_file[path.name, speaker] += found
    lines = [f"{name} {speaker} {count}" for (name, speaker), count in sorted(per_file.items())]
    for speaker, counts in sorted(per_speaker.items()):
        lines.append(f"{speaker}: " + ", ".join(f"{name} {count}" for name, count in counts.items()) + f", total {sum(counts.values())}")
    flagged = [speaker for speaker, counts in sorted(per_speaker.items()) if sum(counts.values()) >= threshold]
    return lines + [f"Flagged: {', '.join(flagged) or 'none'}"]


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, want in zip(got, expected):
        if mine != want:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got}"}
    return {"correct": True, "reason": "the tally and the flagged speakers are right"}
