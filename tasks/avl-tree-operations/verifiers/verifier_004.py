"""Use case 004 of avl-tree-operations: the review sheet problem the prompt quotes, on an AVL tree, since it names
no type."""

from tree import check_tree, replay, the_smallest

EXPECTED = replay(
    "avl",
    [("insert", key) for key in range(1, 18)]
    + [("insert", 7), ("delete", 20), ("delete all", lambda key: key % 3 == 0), ("undo",)]
    + [("delete", the_smallest(1)), ("delete", the_smallest(1)), ("delete", the_smallest(17))]
    + [("undo",), ("undo",)],
)


def check(run):
    return check_tree(run, EXPECTED)
