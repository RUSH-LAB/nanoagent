import csv

from hamming import FILES, answer, check_answer

with (FILES / "007/loopback.csv").open(encoding="utf-8", newline="") as capture:
    WORDS = [row["receive"] for row in csv.DictReader(capture)]
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
