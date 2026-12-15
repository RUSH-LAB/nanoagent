"""Score against the rounded panel mean or a level supported by two evaluators."""

import csv
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = ["response", "criterion1", "criterion2", "criterion3", "criterion4", "criterion5"]


def standard(marks):
    center = (sum(marks) + 2) // 5
    return center, {center} | {mark for mark in marks if marks.count(mark) >= 2}


def targets(case):
    questions = json.loads((HERE.parent / "use-cases/files" / case / "papers.json").read_text(encoding="utf-8"))
    scores = {}
    with (HERE / "ratings.csv").open(encoding="utf-8", newline="") as source:
        reader = csv.reader(source)
        next(reader)
        for response, criterion, *marks in reader:
            key = response, criterion
            if key in scores or len(marks) != 5 or not set(marks) <= {"1", "2", "3", "4"}:
                raise ValueError(f"invalid panel ratings for {key}")
            scores[key] = standard(list(map(int, marks)))
    return {
        answer["id"]: [scores[answer["id"], criterion["name"]] for criterion in question["rubric"]]
        for question in questions for answer in question["responses"]
    }


def expected(case, *, upper=False):
    """The upper accepted boundary gives the checker an invalid one-digit increment. Reports use the mean."""
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER)
    for key, criteria in targets(case).items():
        writer.writerow([key, *(max(allowed) if upper else center for center, allowed in criteria)])
    return {"grades.csv": output.getvalue()}


def evaluate(path, case):
    """Pair each submitted score with the corresponding panel standard."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.reader(file, strict=True))
    if not rows or rows[0] != HEADER:
        raise ValueError(f"expected header {','.join(HEADER)}")
    packet = targets(case)
    if len(rows) != len(packet) + 1:
        raise ValueError(f"got {len(rows)} rows including header, expected {len(packet) + 1}")
    for index, (row, (key, criteria)) in enumerate(zip(rows[1:], packet.items(), strict=True), 2):
        if len(row) != len(HEADER) or row[0] != key:
            raise ValueError(f"row {index}: expected {key} and five scores, got {row!r}")
        for column, (value, (center, allowed)) in enumerate(zip(row[1:], criteria, strict=True), 1):
            if value not in {"1", "2", "3", "4"}:
                raise ValueError(f"Row {','.join(row)!r}, criterion{column}: invalid score {value!r}")
            yield row, column, int(value), center, allowed


def check_file(run, case):
    try:
        for row, column, mark, _, allowed in evaluate(Path(run) / "workspace/grades.csv", case):
            if mark not in allowed:
                return {"correct": False, "reason": f"Row {','.join(row)!r}, criterion{column}: got {mark}, expected one of {sorted(allowed)}"}
    except (OSError, ValueError, csv.Error) as exc:
        return {"correct": False, "reason": f"Cannot grade grades.csv: {exc}"}
    return {"correct": True, "reason": "All scores match the rounded mean or have at least two votes"}
