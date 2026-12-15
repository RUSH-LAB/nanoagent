"""Received words in packet export order."""

import csv

from hamming import FILES, answer, check_answer

with (FILES / "003/packets.csv").open(encoding="utf-8", newline="") as packets:
    WORDS = [row["bits"] for row in csv.DictReader(packets)]
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
