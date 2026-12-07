"""Writes lsh-markdown-auditor's Markdown files, use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import json
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import reference  # noqa: E402
import snippets  # noqa: E402
from snippets import FILES, answer  # noqa: E402

F = "```"
SORTING = f"""# Sorting Algorithms

## Bubble Sort

{F}python
# implement bubble sort
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr
{F}

## Quick Sort

{F}Python
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[0]
    left = [x for x in arr[1:] if x <= pivot]
    right = [x for x in arr[1:] if x > pivot]
    return quick_sort(left) + [pivot] + quick_sort(right)
{F}

## Merge Sort

{F}python
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def merge(left, right)
    out = []
    while left and right:
        out.append(left.pop(0) if left[0] <= right[0] else right.pop(0))
    return out + left + right
{F}

## Running it

{F}bash
python -c "from sorting import quick_sort; print(quick_sort([3, 1, 2]))"
{F}

## Try it yourself

{F}python
data = [5, 2, 9, 1]
print(bubble_sort(data)
{F}
"""

README = f"""# csvtidy

Small helpers for cleaning CSV exports.

## Install

{F}bash
pip install csvtidy
{F}

## Usage

1. Load a file:

   {F}python
   from csvtidy import load
   rows = load("export.csv")
   {F}

2. Drop empty columns:

   {F}python
   from csvtidy import drop_empty
   rows = drop_empty(rows)
     print(len(rows))
   {F}

3. Save it again:

   ~~~python
   from csvtidy import save
   save(rows, "clean.csv")
   ~~~

## Configuration

~~~~python
OPTIONS = {{
    "delimiter": ",",
    "encoding": "utf-8",
~~~
    "strip": True,
}}
~~~~

## Changelog

- 0.3: added drop_empty
"""

NOTES = f"""# Week 4 notes: generators

How to show a code block in Markdown:

````markdown
{F}python
def broken(
{F}
````

## A generator

{F}python
def countdown(n):
    while n > 0:
        yield n
        n -= 1
{F}

## yield from

{F}python
def chain(*iterables):
    for it in iterables:
        yield from it
{F}

## Generator expressions

{F}python
squares = (x * x for x in range(10))
total = sum(squares
"""

LESSON = f"""# Lesson 7: dictionaries

Dictionaries map keys to values.

{F}python
ages = {{"ana": 31, "ben": 27}}
ages["cleo"] = 45
for name, age in ages.items():
    print(f"{{name}} is {{age}}")
{F}

## Counting words

{F}python
from collections import Counter

text = "the cat and the hat"
counts = Counter(text.split())
if counts["the"] > 1
    print("the is common")
{F}

## Output

{F}text
the is common
{F}

## Dictionary comprehensions

{F}python
lengths = {{word: len(word) for word in ["a", "bb", "ccc"]}}
print(lengths)
{F}

## Exercise

{F}python
def invert(d):
    return {{v: k for k, v in d.items()}}

def merge(a, b):
    out = dict(a)
    out.update(b)
    return out

print(invert({{"x": 1}})))
{F}
"""

APPENDIX = f"""# Appendix B: code listings

## Listing B.1

~~~python
import json

def load(path):
    with open(path) as f:
        return json.load(f)
~~~

## Listing B.2

{F}{F[0]}python
def show(rows):
    print("{F}")
    for row in rows:
        print(row)
{F}
    return len(rows)
{F}{F[0]}

## Listing B.3

{F}python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({{self.x}}, {{self.y}})"

    def dist(self, other):
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5
    def bad(self):
    return 0
{F}

## Listing B.4

{F}python3
print("tagged python3, not python")
x = = 1
{F}
"""

CASES = {
    "001": ("sorting.md", SORTING, "\n",
            "Before I publish sorting.md, can you check which of its Python snippets actually parse?"),
    "002": ("README.md", README, "\n",
            "Can you go through the Python examples in our README.md and tell me if any of them have syntax errors?"),
    "003": ("week4_notes.md", NOTES, "\r\n",
            "I wrote week4_notes.md on my Windows laptop. Could you check all the Python code blocks in it for syntax"
            " errors? I think I may have forgotten to close one."),
    "004": ("lesson7.md", LESSON, "\n",
            "A student reported that one of the examples in lesson7.md doesn't run. Can you check every Python block in"
            " it and tell me which ones are broken and where?"),
    "005": ("appendix_b.md", APPENDIX, "\n",
            "Please check the Python listings in appendix_b.md for syntax errors before it goes to the printer."),
}
inputs = {}
for case, (name, text, newline, prompt) in CASES.items():
    (FILES / case).mkdir(parents=True, exist_ok=True)
    (FILES / case / name).write_bytes(text.replace("\n", newline).encode())
    inputs[case] = name
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}},
        indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of lsh-markdown-auditor: every Python block of {name}."""\n\n'
        "from snippets import answer, check_answer\n\n"
        f'EXPECTED = answer("{case}", "{name}")\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(case, name))

right = {case: answer(case, name) for case, name in inputs.items()}


def changes(label, **patched):
    where = {key: snippets if key == "reference_audit" else reference for key in patched}
    saved = {key: getattr(where[key], key) for key in patched}
    for key, value in patched.items():
        setattr(where[key], key, value)
    try:
        found = [case for case, name in inputs.items() if answer(case, name) != right[case]]
    finally:
        for key, value in saved.items():
            setattr(where[key], key, value)
    assert found, label
    print(f"{label}: changes cases {found}")


fence = reference.fence_of
changes("tilde fences ignored", fence_of=lambda line: None if line.lstrip(" ")[:1] == "~" else fence(line))
changes("python tag case-sensitive", fence_of=lambda line: (lambda f: f and (f[0], f[1], f[2], f[3].replace("Python", "Pyth0n")))(fence(line)))
changes("python3 tag counted", fence_of=lambda line: (lambda f: f and (f[0], f[1], f[2], f[3].replace("python3", "python")))(fence(line)))
changes("any fence closes a block", fence_of=lambda line: (lambda f: f and (f[0], "`", 3, f[3]))(fence(line)))
changes("indented blocks not dedented", fence_of=lambda line: (lambda f: f and (0, f[1], f[2], f[3]))(fence(line)))


def no_nesting(given, workspace):
    """Every python fence line opens a block, even inside another block."""
    lines = given.markdown.replace("\r\n", "\n").split("\n")
    out = reference.AuditOutput([], [], True)
    for n, line in enumerate(lines):
        f = fence(line)
        if f and f[3].split()[:1] and f[3].split()[0].lower() == "python":
            out.blocks.append(reference.reference_audit(reference.AuditInput("\n".join(lines[n:])), None).blocks[0])
            out.blocks[-1].line = n + 1
    return out


changes("fences inside other blocks counted", reference_audit=no_nesting)
changes("error line counted within the block", reference_audit=lambda given, workspace, ra=reference.reference_audit: (
    lambda out: [setattr(b, "line", 0) for b in out.blocks if not b.valid] and out or out)(ra(given, workspace)))
