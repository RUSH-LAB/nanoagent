"""Use case 002 of avl-tree-operations: the red-black problem set question the prompt quotes."""

from tree import check_tree, replay, the_root, the_roots_right_child, the_smallest

EXPECTED = replay(
    "red-black",
    [("insert", key) for key in range(1, 21)]
    + [("insert", 7), ("delete", 25), ("delete all", lambda key: key % 3 == 0), ("undo",)]
    + [("delete", the_root), ("delete", the_roots_right_child), ("delete", the_smallest(20)), ("delete", 25)]
    + [("undo",), ("undo",)],
)


def check(run):
    return check_tree(run, EXPECTED)
