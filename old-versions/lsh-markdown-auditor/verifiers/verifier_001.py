"""Use case 001 of lsh-markdown-auditor: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/lsh-markdown-auditor/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'blocks': [{'index': 0,
             'line': 5,
             'code': '# implement bubble sort\n'
                     'def bubble_sort(arr):\n'
                     '    n = len(arr)\n'
                     '    for i in range(n):\n'
                     '        for j in range(0, n-i-1):\n'
                     '            if arr[j] > arr[j+1]:\n'
                     '                arr[j], arr[j+1] = arr[j+1], arr[j]\n'
                     '    return arr',
             'closed': True,
             'valid': True,
             'error': ''},
            {'index': 1,
             'line': 18,
             'code': 'def quick_sort(arr):\n'
                     '    if len(arr) <= 1:\n'
                     '        return arr\n'
                     '    pivot = arr[0]\n'
                     '    left = [x for x in arr[1:] if x <= pivot]\n'
                     '    right = [x for x in arr[1:] if x > pivot]\n'
                     '    return quick_sort(left) + [pivot] + quick_sort(right)',
             'closed': True,
             'valid': True,
             'error': ''},
            {'index': 2,
             'line': 30,
             'code': 'def broken(\n    return 1',
             'closed': True,
             'valid': False,
             'error': "line 1: '(' was never closed"}],
 'headings': [{'level': 1, 'title': 'Sorting Algorithms', 'line': 1},
              {'level': 2, 'title': 'Bubble Sort', 'line': 3},
              {'level': 2, 'title': 'Quick Sort', 'line': 16},
              {'level': 3, 'title': 'A broken snippet', 'line': 28},
              {'level': 3, 'title': 'A text block', 'line': 35}],
 'all_valid': False}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    # Replicate the verifier's scanning logic exactly.
    RUN = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
    ATX = re.compile(r"^ {0,3}(#{1,6})([ \t].*)$")

    def lines_of(text):
        return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    def fence_at(line):
        found = RUN.match(line)
        if found is None:
            return None
        indent, run, info = found.groups()
        if run[0] == "`" and "`" in info:
            return None
        return len(indent), run[0], len(run), info

    def heading_at(line):
        found = ATX.match(line)
        if found is None:
            return None
        text = found.group(2).strip(" \t")
        if not text or text[0].isspace():
            return None
        trimmed = text.rstrip("#")
        if trimmed != text and trimmed[-1:] in (" ", "\t"):
            text = trimmed.rstrip(" \t")
        return len(found.group(1)), text

    def scan(markdown):
        lines = lines_of(markdown)
        blocks = []
        headings = []
        row = 0
        while row < len(lines):
            opened = fence_at(lines[row])
            if opened is None:
                heading = heading_at(lines[row])
                if heading is not None:
                    headings.append((heading[0], heading[1], row + 1))
                row += 1
                continue
            indent, mark, size, info = opened
            first = row + 1
            row += 1
            body = []
            closed = False
            while row < len(lines):
                end = fence_at(lines[row])
                row += 1
                if end is not None and end[1] == mark and end[2] >= size and not end[3].strip():
                    closed = True
                    break
                text = lines[row - 1]
                spaces = len(text) - len(text.lstrip(" "))
                body.append(text[min(indent, spaces):])
            words = info.split()
            if words and words[0].lower() == "python":
                blocks.append((first, "\n".join(body), closed))
        return blocks, headings

    # The exact markdown from the case.
    markdown = "# Sorting Algorithms\n\n## Bubble Sort\n\n```python\n# implement bubble sort\ndef bubble_sort(arr):\n    n = len(arr)\n    for i in range(n):\n        for j in range(0, n-i-1):\n            if arr[j] > arr[j+1]:\n                arr[j], arr[j+1] = arr[j+1], arr[j]\n    return arr\n```\n\n## Quick Sort\n\n```Python\ndef quick_sort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[0]\n    left = [x for x in arr[1:] if x <= pivot]\n    right = [x for x in arr[1:] if x > pivot]\n    return quick_sort(left) + [pivot] + quick_sort(right)\n```\n\n### A broken snippet ###\n\n```python\ndef broken(\n    return 1\n```\n\n### A text block\n\n```text\n# Not a heading\n```python\nprint(\"not counted\")\n```\n```\n\n### An unclosed block\n\n```python\nx = 1\ny = 2"

    expected_blocks, expected_headings = scan(markdown)

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.exists():
        return {"correct": False, "reason": "answer.json missing"}
    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a dict"}
    if answer.get("refused"):
        return {"correct": False, "reason": "answer refused"}

    if set(answer) != set(EXPECTED):
        return {"correct": False, "reason": f"answer.json has the fields {sorted(answer)}, not {sorted(EXPECTED)}"}
    blocks = answer.get("blocks")
    headings = answer.get("headings")
    all_valid = answer.get("all_valid")
    if not isinstance(blocks, list) or not isinstance(headings, list):
        return {"correct": False, "reason": "blocks and headings must be lists"}

    if len(blocks) != len(expected_blocks):
        return {"correct": False, "reason": f"expected {len(expected_blocks)} blocks, got {len(blocks)}"}

    # Compare blocks.
    for i, (expected_line, expected_code, expected_closed) in enumerate(expected_blocks):
        b = blocks[i]
        if not isinstance(b, dict):
            return {"correct": False, "reason": f"block {i} is not a dict"}
        if set(b) != set(EXPECTED["blocks"][0]) or not isinstance(b["error"], str):
            return {"correct": False, "reason": f"block {i} must have exactly the fields {sorted(EXPECTED['blocks'][0])}, error as text"}
        if b.get("index") != i:
            return {"correct": False, "reason": f"block {i} index mismatch"}
        if b.get("line") != expected_line:
            return {"correct": False, "reason": f"block {i} line mismatch"}
        if b.get("code") != expected_code:
            return {"correct": False, "reason": f"block {i} code mismatch"}
        if b.get("closed") != expected_closed:
            return {"correct": False, "reason": f"block {i} closed mismatch"}
        valid = b.get("valid")
        error = b.get("error", "")
        if valid != (error == ""):
            return {"correct": False, "reason": f"block {i} valid/error mismatch"}
        if valid is not EXPECTED["blocks"][i]["valid"]:
            return {"correct": False, "reason": f"block {i} valid is {json.dumps(valid)}, not {json.dumps(EXPECTED['blocks'][i]['valid'])}"}

    # Compare headings.
    if len(headings) != len(expected_headings):
        return {"correct": False, "reason": f"expected {len(expected_headings)} headings, got {len(headings)}"}
    for i, (expected_level, expected_title, expected_line) in enumerate(expected_headings):
        h = headings[i]
        if not isinstance(h, dict):
            return {"correct": False, "reason": f"heading {i} is not a dict"}
        if set(h) != set(EXPECTED["headings"][0]):
            return {"correct": False, "reason": f"heading {i} must have exactly the fields {sorted(EXPECTED['headings'][0])}"}
        if h.get("level") != expected_level:
            return {"correct": False, "reason": f"heading {i} level mismatch"}
        if h.get("title") != expected_title:
            return {"correct": False, "reason": f"heading {i} title mismatch"}
        if h.get("line") != expected_line:
            return {"correct": False, "reason": f"heading {i} line mismatch"}

    # Check all_valid.
    if all_valid != all(b["valid"] and b["closed"] for b in blocks):
        return {"correct": False, "reason": "all_valid disagrees with blocks"}

    return {"correct": True, "reason": "answer matches the audit"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
