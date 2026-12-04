"""Use case 002 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 60",
    "Rotations: 0",
    "20: left none, right none",
    "30: left 20, right 40",
    "40: left none, right none",
    "60: left 30, right 70",
    "65: left none, right none",
    "70: left 65, right 80",
    "80: left none, right none",
]


def check(run):
    return check_tree(run, EXPECTED)
