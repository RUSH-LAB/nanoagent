"""Use case 005 of avl-tree-operations: the red-black test input tree-log.txt the TA sent."""

from tree import check_tree, log, replay

EXPECTED = replay("red-black", log("005/tree-log.txt"))


def check(run):
    return check_tree(run, EXPECTED)
