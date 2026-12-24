import random
from pathlib import Path

import pytest

from contract import AuditInput
from plugin import audit_markdown, reference_audit

DOC = """# Explaining binary search

Intro text.

## The code

```python
def search(items, target):
    low, high = 0, len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
    return -1
```

### Broken version

```python
def search(items, target
    return -1
```

```text
# not a heading
```python
```
"""


def run(markdown):
    return audit_markdown(AuditInput(markdown=markdown), Path("."))


def test_extracts_blocks_and_headings():
    made = run(DOC)
    assert [(h.level, h.title, h.line) for h in made.headings] == [
        (1, "Explaining binary search", 1),
        (2, "The code", 5),
        (3, "Broken version", 17),
    ]
    assert [(b.index, b.line, b.closed, b.valid) for b in made.blocks] == [(0, 7, True, True), (1, 19, True, False)]
    assert made.blocks[0].code.startswith("def search(items, target):\n    low")
    assert made.blocks[1].error.startswith("line ")
    assert made.all_valid is False


def test_a_document_of_valid_blocks_is_all_valid():
    made = run("```python\nx = 1\n```\n\ntext\n\n```python\nprint(x)\n```\n")
    assert len(made.blocks) == 2 and made.all_valid is True


def test_no_blocks_is_vacuously_valid():
    made = run("# Only a heading\n\nand prose\n")
    assert made.blocks == [] and made.all_valid is True and len(made.headings) == 1


def test_an_empty_block_parses():
    made = run("```python\n```")
    assert made.blocks[0].code == "" and made.blocks[0].valid is True


def test_other_languages_are_ignored():
    made = run("```js\nlet x = 1;\n```\n\n```\nplain\n```\n\n```pythonic\nx\n```\n")
    assert made.blocks == []


def test_the_info_word_is_case_insensitive_and_may_have_attributes():
    made = run("```Python title=demo\nx = 1\n```")
    assert len(made.blocks) == 1 and made.blocks[0].valid


def test_tilde_fences_and_longer_fences_work():
    made = run("~~~python\nx = 1\n~~~\n\n````python\ny = '```'\n````\n")
    assert [b.code for b in made.blocks] == ["x = 1", "y = '```'"]


def test_a_shorter_or_different_fence_does_not_close_a_block():
    made = run("````python\nx = 1\n```\n~~~~\ny = 2\n````\n")
    assert made.blocks[0].code == "x = 1\n```\n~~~~\ny = 2"


def test_headings_inside_code_are_not_headings():
    made = run("```python\n# comment\n```\n\n```text\n# shown\n```\n")
    assert made.headings == []


def test_heading_rules():
    made = run("#NoSpace\n####### seven\n    # indented code\n#\n#  Spaced  ##\n### Closed ###   \n")
    assert [(h.level, h.title) for h in made.headings] == [(1, "Spaced"), (3, "Closed")]


def test_an_unterminated_block_runs_to_the_end_and_is_not_all_valid():
    made = run("# T\n\n```python\nx = 1\n")
    assert made.blocks[0].closed is False and made.blocks[0].valid is True
    assert made.all_valid is False


def test_indented_fences_have_their_indent_removed():
    made = run("  ```python\n  x = 1\n    y = 2\n  ```\n")
    assert made.blocks[0].code == "x = 1\n  y = 2"


def test_windows_line_endings_are_understood():
    assert run("```python\r\nx = 1\r\n```\r\n").blocks[0].code == "x = 1"


def test_a_four_space_fence_is_not_a_fence():
    assert run("    ```python\n    x = 1\n    ```\n").blocks == []


def test_invalid_python_is_reported_not_dropped():
    made = run("```python\nx = = 1\n```\n```python\nprint('ok')\n```\n")
    assert [b.valid for b in made.blocks] == [False, True]
    assert all((b.error == "") == b.valid for b in made.blocks)


@pytest.mark.parametrize("markdown", [DOC, "", "```python", "```python\n", "# \n```", "~~~python\n~~~"])
def test_both_implementations_agree(markdown):
    assert run(markdown) == reference_audit(AuditInput(markdown=markdown), Path("."))


def test_both_implementations_agree_on_random_documents():
    pieces = ["```python", "```", "~~~python", "~~~", "# H", "## H ##", "x = 1", "def f(:", "  ```python", "text", ""]
    rng = random.Random(3)
    for _ in range(300):
        markdown = "\n".join(rng.choice(pieces) for _ in range(rng.randint(0, 12)))
        assert run(markdown) == reference_audit(AuditInput(markdown=markdown), Path("."))
