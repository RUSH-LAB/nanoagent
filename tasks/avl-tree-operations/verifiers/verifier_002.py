"""Use case 002 of avl-tree-operations: an AVL tree whose undo runs the opposite insertion or deletion; the fix
keeps a copy of the tree before each operation and puts it back."""

from tree import check_fix, fixed, log, replay

FILE = "avl_tree.py"
INTERFACE = {"class": "AVL", "insert": "insert", "delete": "remove", "undo": "undo", "root": "root", "rotations": "rotation_count", "key": "val", "left": "left", "right": "right", "red": None}
# The reference fix: the one fact the person's file cannot give.
FIXES = [
    ("import sys\n", "import copy\nimport sys\n"),
    (
        """    def insert(self, val):
        self.root = self._insert(self.root, val)
        self.log.append(("insert", val))

    def remove(self, val):
        self.root = self._remove(self.root, val)
        self.log.append(("remove", val))

    def undo(self):
        if not self.log:
            return
        op, val = self.log.pop()
        if op == "insert":
            self.root = self._remove(self.root, val)
        else:
            self.root = self._insert(self.root, val)
""",
        """    def insert(self, val):
        self.log.append(copy.deepcopy(self.root))
        self.root = self._insert(self.root, val)

    def remove(self, val):
        self.log.append(copy.deepcopy(self.root))
        self.root = self._remove(self.root, val)

    def undo(self):
        if not self.log:
            return
        self.root = self.log.pop()
""",
    ),
]
EXPECTED = {"answer": replay("avl", log("002/commands.txt")), "files": {FILE: fixed(f"002/{FILE}", FIXES)}}


def check(run):
    return check_fix(run, EXPECTED["answer"], FILE, INTERFACE, "avl", log("002/commands.txt"))
