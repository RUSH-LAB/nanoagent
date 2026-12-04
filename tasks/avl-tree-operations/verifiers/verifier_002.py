"""Use case 002 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 8",
    "Rotations: 40",
    "1: left none, right none, red",
    "2: left 1, right none, black",
    "4: left 2, right 7, black",
    "5: left none, right none, red",
    "7: left 5, right none, black",
    "8: left 4, right 17, black",
    "10: left none, right none, red",
    "11: left 10, right none, black",
    "13: left 11, right 14, red",
    "14: left none, right none, black",
    "17: left 13, right 20, black",
    "18: left none, right none, red",
    "20: left 18, right none, black",
]


def check(run):
    return check_tree(run, EXPECTED)
