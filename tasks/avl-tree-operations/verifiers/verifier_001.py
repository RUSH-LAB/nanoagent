"""Use case 001 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 40",
    "Rotations: 2",
    "10: left none, right none",
    "20: left 10, right none",
    "30: left 20, right 35",
    "35: left none, right none",
    "40: left 30, right 50",
    "45: left none, right none",
    "50: left 45, right 70",
    "70: left none, right none",
]


def check(run):
    return check_tree(run, EXPECTED)
