"""Use case 003 of avl-tree-operations: an iterative AVL tree with parent pointers that stops walking up after the
first rotation, which a deletion may need again higher up; the fix walks on to the root."""

from tree import check_fix, fixed, log, replay

FILE = "avl.py"
INTERFACE = {"class": "AVLTree", "insert": "insert", "delete": "delete", "undo": None, "root": "root", "rotations": "rotations", "key": "key", "left": "left", "right": "right", "red": None}
# The reference fix: the one fact the person's file cannot give.
FIXES = [("                node = self._rotate_right(node)\n                break\n", "                node = self._rotate_right(node)\n"), ("                node = self._rotate_left(node)\n                break\n", "                node = self._rotate_left(node)\n")]
EXPECTED = {"answer": replay("avl", log("003/test2.txt")), "files": {FILE: fixed(f"003/{FILE}", FIXES)}}


def check(run):
    return check_fix(run, EXPECTED["answer"], FILE, INTERFACE, "avl", log("003/test2.txt"))
