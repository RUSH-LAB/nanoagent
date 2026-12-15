"""Determine the chosen option from the original booklet and class export."""

import csv
import io
import re
from pathlib import Path

FILES = Path(__file__).resolve().parents[1] / "use-cases/files"


def normalize(text):
    return re.sub(r"\s*([+()/%-])\s*", r"\1", " ".join(text.casefold().split()))


def one_slip(text, printed):
    # Try a single edit within an eligible word, keeping its surroundings fixed.
    for match in re.finditer(r"\b[a-z]{5,}\b", printed):
        left, right = printed[: match.start()], printed[match.end() :]
        if not text.startswith(left) or not text.endswith(right):
            continue
        word = match.group()
        given = text[len(left) : len(text) - len(right)]
        if not given.isalpha():
            continue
        for i in range(len(word) + 1):
            if given[:i] != word[:i]:
                continue
            if given[i + 1 :] in (word[i:], word[i + 1 :]) or given[i:] == word[i + 1 :]:
                return True
            if given[i:] == word[i : i + 2][::-1] + word[i + 2 :]:
                return True
    return False


def selected(text, choices):
    text = normalize(text).rsplit("final:", 1)[-1].strip()
    for position, label in zip(("first", "second", "third", "fourth"), choices):
        if text in {label, label + ".", position}:
            return label
    prefix = re.match(r"([a-z])\.\s*", text)
    if prefix:
        text = text[prefix.end() :]
    exact = [label for label, option in choices.items() if text == option]
    matches = exact or [label for label, option in choices.items() if one_slip(text, option)]
    if len(matches) == 1 and (not prefix or prefix[1] == matches[0]):
        return matches[0]
    return None


def solve(case):
    folder = FILES / case
    questions = {}
    for block in (folder / "exam.txt").read_text().strip().split("\n\n")[1:]:
        number = block.split(".", 1)[0]
        questions[number] = {label.lower(): normalize(option) for label, option in re.findall(r"^([A-Z])\. (.+)$", block, re.M)}
    with (folder / "key.csv").open() as file:
        key = {row["Question"]: row["Correct"].lower() for row in csv.DictReader(file)}
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    with (folder / "responses.csv").open(newline="") as file:
        rows = csv.reader(file)
        header = next(rows)
        writer.writerow(header)
        for student, *answers in rows:
            scores = [int(selected(answer, questions[q]) == key[q]) for q, answer in zip(header[1:], answers, strict=True)]
            writer.writerow([student, *scores])
    return {"grades.csv": output.getvalue()}


def check_file(run, expected):
    target = list(csv.reader(io.StringIO(expected["grades.csv"])))
    try:
        with (Path(run) / "workspace/grades.csv").open(encoding="utf-8-sig", newline="") as file:
            actual = [row for row in csv.reader(file, strict=True) if row]
    except (OSError, UnicodeError, csv.Error) as error:
        return {"correct": False, "reason": f"Cannot read grades.csv: {error}"}
    for i, (got, want) in enumerate(zip(actual, target), 1):
        if got != want:
            return {"correct": False, "reason": f"grades.csv row {i}: got {','.join(got)!r}, expected {','.join(want)!r}"}
    if len(actual) != len(target):
        return {"correct": False, "reason": f"Found {len(actual)} rows, expected {len(target)}"}
    return {"correct": True, "reason": "All item marks match in roster order"}
