"""Use case 005 of avl-tree-operations: a plain binary search tree whose undo skips the operations that changed
nothing, so undo takes back an older one; the fix saves the tree before every operation."""

from tree import check_fix, fixed, log, replay

FILE = "bst.py"
INTERFACE = {"class": "BinarySearchTree", "insert": "insert", "delete": "delete", "undo": "undo", "root": "root", "rotations": None, "key": "data", "left": "left", "right": "right", "red": None}
# The reference fix: the one fact the person's file cannot give.
FIXES = [
    ("        if self.search(data):\n            return\n        self.undo_stack.append(copy_tree(self.root))\n", "        self.undo_stack.append(copy_tree(self.root))\n        if self.search(data):\n            return\n"),
    ("        if not self.search(data):\n            return\n        self.undo_stack.append(copy_tree(self.root))\n", "        self.undo_stack.append(copy_tree(self.root))\n        if not self.search(data):\n            return\n"),
]
EXPECTED = {"answer": replay("bst", log("005/operations.txt")), "files": {FILE: fixed(f"005/{FILE}", FIXES)}}


def check(run):
    return check_fix(run, EXPECTED["answer"], FILE, INTERFACE, "bst", log("005/operations.txt"))
