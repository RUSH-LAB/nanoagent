"""Use case 003 of avl-tree-operations: the plain binary search tree session log operations.txt."""

from tree import check_tree, log, replay

EXPECTED = replay("bst", log("003/operations.txt"))


def check(run):
    return check_tree(run, EXPECTED)
