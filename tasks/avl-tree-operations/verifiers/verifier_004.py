"""Use case 004 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 40",
    "Rotations: 6",
    "10: left none, right none, black",
    "20: left 10, right 30, red",
    "30: left none, right none, black",
    "40: left 20, right 60, black",
    "60: left none, right none, black",
]


def check(run):
    return check_tree(run, EXPECTED)
