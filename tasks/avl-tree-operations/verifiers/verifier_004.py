"""Use case 004 of avl-tree-operations: the review packet problem the prompt quotes, on an AVL tree, since it names
no type."""

from tree import check_tree, replay, the_root, the_smallest

EXPECTED = replay(
    "avl",
    [("insert", key) for key in [50, 25, 75, 10, 30, 60, 90, 5, 15, 27, 35, 55, 65, 80, 95, 1, 12]]
    + [("insert", 30), ("delete all", lambda key: key > 70), ("undo",)]
    + [("delete", 25), ("delete", the_smallest(20)), ("undo",), ("undo",)]
    + [("delete", the_root), ("delete", the_root)],
)


def check(run):
    return check_tree(run, EXPECTED)
