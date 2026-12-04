"""Use case 005 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 10",
    "Rotations: 1",
    "-5: left none, right none",
    "10: left -5, right 20",
    "15: left none, right none",
    "20: left 15, right none",
]


def check(run):
    return check_tree(run, EXPECTED)
