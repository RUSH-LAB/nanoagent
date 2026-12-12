"""Use case 004 of avl-tree-operations: a left-leaning red-black tree with undo whose insertion flips colors before
its rotations; the fix rotates first, then flips."""

from tree import check_fix, fixed, log, replay

FILE = "llrb.py"
INTERFACE = {"class": "RedBlackBST", "insert": "put", "delete": "delete", "undo": "undo", "root": "root", "rotations": "rotations", "key": "key", "left": "left", "right": "right", "red": ["color", True]}
# The reference fix: the one fact the person's file cannot give.
FIXES = [(
    """        if is_red(h.left) and is_red(h.right):
            self.flip_colors(h)
        if is_red(h.right) and not is_red(h.left):
            h = self.rotate_left(h)
        if is_red(h.left) and is_red(h.left.left):
            h = self.rotate_right(h)
        return h

    # ----- deletion -----
""",
    """        if is_red(h.right) and not is_red(h.left):
            h = self.rotate_left(h)
        if is_red(h.left) and is_red(h.left.left):
            h = self.rotate_right(h)
        if is_red(h.left) and is_red(h.right):
            self.flip_colors(h)
        return h

    # ----- deletion -----
""",
)]
EXPECTED = {"answer": replay("red-black", log("004/tree-log.txt")), "files": {FILE: fixed(f"004/{FILE}", FIXES)}}


def check(run):
    return check_fix(run, EXPECTED["answer"], FILE, INTERFACE, "red-black", log("004/tree-log.txt"))
