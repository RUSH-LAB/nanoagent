"""Use case 003 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: none",
    "Rotations: 0",
]


def check(run):
    return check_tree(run, EXPECTED)
