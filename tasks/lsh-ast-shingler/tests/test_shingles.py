from pathlib import Path

import pytest

from contract import ShingleInput
from plugin import extract_shingles, reference_shingles

SNIPPETS = [
    "x = 1",
    "def add(a, b):\n    return a + b\n",
    "for i in range(3):\n    if i % 2:\n        print(i)\n",
    "class A:\n    def f(self):\n        return [n for n in range(4)]\n",
    "try:\n    pass\nexcept ValueError as e:\n    raise\nfinally:\n    del e\n",
    "async def go():\n    async with a as b:\n        await b\n",
    "match p:\n    case [x, *rest]:\n        pass\n    case _:\n        pass\n",
    "f'{x!r:>{w}}' + 'a' 'b'\n",
]


def run(source, k):
    return extract_shingles(ShingleInput(source=source, k=k), Path("."))


def test_node_types_are_preorder_without_contexts():
    made = run("x = 1", 1)
    assert made.node_types == ["Module", "Assign", "Name", "Constant"]


def test_counts_every_contiguous_shingle():
    made = run("x = y = 1", 2)
    assert made.node_types == ["Module", "Assign", "Name", "Name", "Constant"]
    pairs = {tuple(s.nodes): s.count for s in made.shingles}
    assert pairs == {
        ("Module", "Assign"): 1,
        ("Assign", "Name"): 1,
        ("Name", "Name"): 1,
        ("Name", "Constant"): 1,
    }
    assert made.total == 4 and made.distinct == 4


def test_repeated_shingles_are_counted_and_ordered_by_first_occurrence():
    made = run("a = 1\nb = 2\nc = 3\n", 2)
    assert [(tuple(s.nodes), s.count) for s in made.shingles] == [
        (("Module", "Assign"), 1),
        (("Assign", "Name"), 3),
        (("Name", "Constant"), 3),
        (("Constant", "Assign"), 2),
    ]
    assert made.total == 9 and made.distinct == 4


def test_k_equal_to_the_sequence_length_gives_one_shingle():
    made = run("x = 1", 4)
    assert made.total == 1 and made.shingles[0].nodes == made.node_types


def test_k_longer_than_the_sequence_gives_no_shingles():
    made = run("x = 1", 5)
    assert made.shingles == [] and made.total == 0 and made.distinct == 0


def test_empty_module_is_one_node():
    made = run("", 1)
    assert made.node_types == ["Module"] and made.total == 1


@pytest.mark.parametrize("k", [0, -3])
def test_k_below_one_is_rejected(k):
    with pytest.raises(ValueError, match="at least 1"):
        run("x = 1", k)
    with pytest.raises(ValueError, match="at least 1"):
        reference_shingles(ShingleInput(source="x = 1", k=k), Path("."))


@pytest.mark.parametrize("source", ["def f(:", "x = = 1", "'open", "\x00"])
def test_invalid_python_is_rejected(source):
    with pytest.raises(ValueError, match="not valid Python"):
        run(source, 2)
    with pytest.raises(ValueError, match="not valid Python"):
        reference_shingles(ShingleInput(source=source, k=2), Path("."))


@pytest.mark.parametrize("k", [1, 2, 3, 5, 8])
@pytest.mark.parametrize("source", SNIPPETS)
def test_both_implementations_agree(source, k):
    given = ShingleInput(source=source, k=k)
    assert extract_shingles(given, Path(".")) == reference_shingles(given, Path("."))
