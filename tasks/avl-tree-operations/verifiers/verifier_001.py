"""Use case 001 of avl-tree-operations: the AVL project's test input ops.txt."""

from tree import check_tree, log, replay

EXPECTED = replay("avl", log("001/ops.txt"))


def check(run):
    return check_tree(run, EXPECTED)
