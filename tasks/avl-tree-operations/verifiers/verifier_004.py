"""Use case 004 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 8",
    "Rotations: 16",
    "2: left none, right none",
    "4: left 2, right 7",
    "5: left none, right none",
    "7: left 5, right none",
    "8: left 4, right 13",
    "10: left none, right 11",
    "11: left none, right none",
    "13: left 10, right 16",
    "14: left none, right 15",
    "15: left none, right none",
    "16: left 14, right 17",
    "17: left none, right none",
]


def check(run):
    return check_tree(run, EXPECTED)
