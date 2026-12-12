"""Use case 001 of avl-tree-operations: an AVL tree with undo whose deletion of a node with two children takes the
in-order predecessor; the fix takes the successor."""

from tree import check_fix, fixed, log, replay

FILE = "avl.py"
INTERFACE = {"class": "AVLTree", "insert": "insert", "delete": "delete", "undo": "undo", "root": "root", "rotations": "rotations", "key": "key", "left": "left", "right": "right", "red": None}
# The reference fix: the one fact the person's file cannot give.
FIXES = [(
    """            pred = node.left
            while pred.right is not None:
                pred = pred.right
            node.key = pred.key
            node.left = self._delete(node.left, pred.key)
""",
    """            succ = node.right
            while succ.left is not None:
                succ = succ.left
            node.key = succ.key
            node.right = self._delete(node.right, succ.key)
""",
)]
EXPECTED = {"answer": replay("avl", log("001/ops.txt")), "files": {FILE: fixed(f"001/{FILE}", FIXES)}}


def check(run):
    return check_fix(run, EXPECTED["answer"], FILE, INTERFACE, "avl", log("001/ops.txt"))
