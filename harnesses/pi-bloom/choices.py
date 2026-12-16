"""Resolve single-choice exports using only the printed exam, key and response sheet."""

import csv
import re
import sys
from functools import cache
from hashlib import blake2b
from pathlib import Path

from rpc import serve


def clean(text):
    return re.sub(r"\s*([+*/=()%-])\s*", r"\1", " ".join(text.casefold().split()))


def one_edit(a, b):
    if len(a) > len(b):
        a, b = b, a
    i = next((i for i, ch in enumerate(a) if ch != b[i]), len(a))
    if len(a) != len(b):
        return a[i:] == b[i + 1:]
    return a[i+1:] == b[i+1:] or (a[i:i+2] == b[i:i+2][::-1] and a[i+2:] == b[i+2:])


def slip(option, answer):
    left, right = (re.findall(r"[^\W\d_]+|[\W\d_]+", text) for text in (option, answer))
    if len(left) != len(right):
        return False
    diff = [(a, b) for a, b in zip(left, right) if a != b]
    if len(diff) != 1:
        return False
    a, b = diff[0]
    return len(a) >= 5 and a.isalpha() and b.isalpha() and one_edit(a, b)


def signatures(word):
    # A single substitution, deletion, insertion or adjacent swap shares a deletion key.
    for i in range(len(word) + 1):
        digest = blake2b((word[:i] + word[i+1:]).encode(), digest_size=6).digest()
        yield sum(1 << (k % 2048 + j * 2048) for j, k in enumerate(memoryview(digest).cast("H")))


def resolver(options, bloom):
    masks = {}
    if bloom:
        for label, option in options.items():
            mask = 0
            for bits in signatures(option):
                mask |= bits
            masks[label] = mask

    def resolve(value):
        position = {"first": "a", "second": "b", "third": "c", "fourth": "d"}
        if value in position:
            return position[value]
        prefix = re.fullmatch(r"([a-d])(?:\.(.*))?", value)
        if prefix:
            if not prefix[2]:
                return prefix[1]
            value = prefix[2].strip()
        matches = [key for key, text in options.items() if value == text]
        if not matches:
            keys = list(signatures(value)) if bloom else []
            for key, text in options.items():
                if bloom and not any(masks[key] & bits == bits for bits in keys):
                    continue
                if slip(text, value):
                    matches.append(key)
        if len(matches) == 1 and (not prefix or prefix[1] == matches[0]):
            return matches[0]
        return None

    return resolve


def grade():
    exam = {}
    for line in Path("exam.txt").read_text().splitlines():
        if question := re.match(r"^(\d+)\.\s", line):
            options = exam[question[1]] = {}
        elif choice := re.match(r"^([A-D])\.\s+(.+)", line):
            options[choice[1].lower()] = clean(choice[2])
    with open("key.csv", newline="") as file:
        key = {r["Question"]: r["Correct"].lower() for r in csv.DictReader(file)}
    with open("responses.csv", newline="") as file:
        header, *rows = csv.reader(file)
    columns = header[1:]
    if header[0] != "Student" or set(columns) != set(key) or any(key[q] not in exam[q] for q in columns):
        raise ValueError("Inconsistent exam, key or response header")
    answers = []
    for q in columns:
        resolve = resolver(exam[q], "bloom" in sys.argv)
        answers.append(cache(resolve) if "cache" in sys.argv else resolve)
    grades = []
    for student, *cells in rows:
        grades.append([student, *(int(get(clean(cell.casefold().rsplit("final:", 1)[-1])) == key[q])
                                  for q, get, cell in zip(columns, answers, cells, strict=True))])
    with open("grades.csv", "w", newline="") as file:
        csv.writer(file).writerows([header, *grades])
    return f"Wrote grades.csv with {len(rows)} students and {len(columns)} questions."


if __name__ == "__main__":
    serve(grade, "Resolve single choices from exam.txt, key.csv and responses.csv under the skill rules and write grades.csv.", {}, [])
