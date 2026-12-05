"""What every avl-tree-operations verifier checks: the final reply's last <answer> block holds exactly "Root: ...",
"Rotations: ..." and one "key: left L, right R" line per node in increasing key order, as SKILL.md states. The
expected lines come from replay, which follows SKILL.md's rules on the case's operations."""

import json
import re
from pathlib import Path

USE_CASES = Path(__file__).resolve().parent.parent / "use-cases"


class Node:
    """A tree node; every change to a field after it is made goes into the journal, so undo can take it back."""

    __slots__ = ("journal", "key", "left", "right", "height", "red")

    def __init__(self, journal, key):
        for name, value in (("journal", journal), ("key", key), ("left", None), ("right", None), ("height", 1), ("red", True)):
            object.__setattr__(self, name, value)

    def __setattr__(self, name, value):
        self.journal.append((self, name, getattr(self, name)))
        object.__setattr__(self, name, value)


class Tree:
    """A plain binary search tree, AVL tree or left-leaning red-black tree with SKILL.md's rules; every change to
    the root and to a node goes into the journal, and rotations counts every single rotation."""

    def __init__(self, kind):
        self.kind, self.journal, self.rotations, self._root = kind, [], 0, None

    @property
    def root(self):
        return self._root

    @root.setter
    def root(self, node):
        self.journal.append((self, "_root", self._root))
        self._root = node

    def nodes(self):
        """Every node in increasing key order."""
        nodes, stack, node = [], [], self.root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            nodes.append(node)
            node = node.right
        return nodes

    def find(self, key):
        node = self.root
        while node and node.key != key:
            node = node.left if key < node.key else node.right
        return node

    def insert(self, key):
        if self.find(key):
            return
        if self.kind == "bst":
            self.bst_insert(key)
        elif self.kind == "avl":
            self.root = self.avl_insert(self.root, key)
        else:
            self.root = self.rb_insert(self.root, key)
            self.root.red = False

    def delete(self, key):
        if not self.find(key):
            return
        if self.kind == "bst":
            self.bst_delete(key)
        elif self.kind == "avl":
            self.root = self.avl_delete(self.root, key)
        else:
            if not red(self.root.left) and not red(self.root.right):
                self.root.red = True
            self.root = self.rb_delete(self.root, key)
            if self.root:
                self.root.red = False

    # A plain binary search tree, without recursion: its paths may be thousands of nodes long.

    def bst_insert(self, key):
        parent, node = None, self.root
        while node:
            parent, node = node, node.left if key < node.key else node.right
        if parent is None:
            self.root = Node(self.journal, key)
        elif key < parent.key:
            parent.left = Node(self.journal, key)
        else:
            parent.right = Node(self.journal, key)

    def bst_delete(self, key):
        parent, node = None, self.root
        while node.key != key:
            parent, node = node, node.left if key < node.key else node.right
        if node.left and node.right:
            parent, successor = node, node.right
            while successor.left:
                parent, successor = successor, successor.left
            node.key = successor.key
            node, child = successor, successor.right
        else:
            child = node.left or node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child

    # AVL

    def rotate_right(self, node):
        self.rotations += 1
        top = node.left
        node.left, top.right = top.right, node
        update(node)
        update(top)
        return top

    def rotate_left(self, node):
        self.rotations += 1
        top = node.right
        node.right, top.left = top.left, node
        update(node)
        update(top)
        return top

    def rebalance(self, node):
        update(node)
        balance = height(node.left) - height(node.right)
        if balance > 1:
            if height(node.left.left) - height(node.left.right) < 0:
                node.left = self.rotate_left(node.left)
            return self.rotate_right(node)
        if balance < -1:
            if height(node.right.left) - height(node.right.right) > 0:
                node.right = self.rotate_right(node.right)
            return self.rotate_left(node)
        return node

    def avl_insert(self, node, key):
        if not node:
            return Node(self.journal, key)
        if key < node.key:
            node.left = self.avl_insert(node.left, key)
        else:
            node.right = self.avl_insert(node.right, key)
        return self.rebalance(node)

    def avl_delete(self, node, key):
        if key < node.key:
            node.left = self.avl_delete(node.left, key)
        elif key > node.key:
            node.right = self.avl_delete(node.right, key)
        else:
            if not node.left or not node.right:
                return node.left or node.right
            node.key = smallest(node.right).key
            node.right = self.avl_delete(node.right, node.key)
        return self.rebalance(node)

    # Left-leaning red-black

    def turn_left(self, node):
        self.rotations += 1
        top = node.right
        node.right, top.left = top.left, node
        top.red, node.red = node.red, True
        return top

    def turn_right(self, node):
        self.rotations += 1
        top = node.left
        node.left, top.right = top.right, node
        top.red, node.red = node.red, True
        return top

    def fix(self, node, inserting):
        if red(node.right) and not (inserting and red(node.left)):
            node = self.turn_left(node)
        if red(node.left) and red(node.left.left):
            node = self.turn_right(node)
        if red(node.left) and red(node.right):
            flip(node)
        return node

    def rb_insert(self, node, key):
        if not node:
            return Node(self.journal, key)
        if key < node.key:
            node.left = self.rb_insert(node.left, key)
        else:
            node.right = self.rb_insert(node.right, key)
        return self.fix(node, True)

    def move_red_left(self, node):
        flip(node)
        if red(node.right.left):
            node.right = self.turn_right(node.right)
            node = self.turn_left(node)
            flip(node)
        return node

    def move_red_right(self, node):
        flip(node)
        if red(node.left.left):
            node = self.turn_right(node)
            flip(node)
        return node

    def remove_smallest(self, node):
        if not node.left:
            return None
        if not red(node.left) and not red(node.left.left):
            node = self.move_red_left(node)
        node.left = self.remove_smallest(node.left)
        return self.fix(node, False)

    def rb_delete(self, node, key):
        if key < node.key:
            if not red(node.left) and not red(node.left.left):
                node = self.move_red_left(node)
            node.left = self.rb_delete(node.left, key)
        else:
            if red(node.left):
                node = self.turn_right(node)
            if key == node.key and not node.right:
                return None
            if not red(node.right) and not red(node.right.left):
                node = self.move_red_right(node)
            if key == node.key:
                node.key = smallest(node.right).key
                node.right = self.remove_smallest(node.right)
            else:
                node.right = self.rb_delete(node.right, key)
        return self.fix(node, False)


def red(node):
    return node is not None and node.red


def flip(node):
    node.red, node.left.red, node.right.red = not node.red, not node.left.red, not node.right.red


def height(node):
    return node.height if node else 0


def update(node):
    node.height = 1 + max(height(node.left), height(node.right))


def smallest(node):
    while node.left:
        node = node.left
    return node


def the_root(tree):
    return tree.root


def the_roots_right_child(tree):
    return tree.root and tree.root.right


def the_smallest(n):
    """The position "the nth smallest key"."""
    return lambda tree: (tree.nodes()[n - 1:n] or [None])[0]


def log(name):
    """The operations of a case's session log in use-cases/files/: lines "insert K", "delete K" and "undo"."""
    operations = []
    for line in (USE_CASES / "files" / name).read_text(encoding="utf-8").splitlines():
        word, *key = line.split()
        operations.append((word, *map(int, key)))
    return operations


def replay(kind, operations):
    """The answer lines SKILL.md asks for after the operations, from an empty tree of the kind ("bst", "avl" or
    "red-black"): ("insert", key), ("delete", key), ("delete", position), a function giving the node at that
    position or None, ("delete all", test), a deletion of each key in the tree that passes the test in increasing
    order, and ("undo",)."""
    tree, done = Tree(kind), []  # done: each operation not undone, as the journal's length before it
    for operation, *argument in operations:
        if operation == "undo":
            if done:
                mark = done.pop()
                while len(tree.journal) > mark:
                    owner, name, value = tree.journal.pop()
                    object.__setattr__(owner, name, value)
            continue
        if operation == "delete all":
            keys = [node.key for node in tree.nodes() if argument[0](node.key)]
        elif callable(argument[0]):
            node = argument[0](tree)
            keys = [node.key if node else None]
        else:
            keys = argument
        for key in keys:
            done.append(len(tree.journal))
            if key is not None:
                (tree.insert if operation == "insert" else tree.delete)(key)
    lines = [f"Root: {tree.root.key if tree.root else 'none'}", f"Rotations: {tree.rotations}"]
    for node in tree.nodes():
        line = f"{node.key}: left {node.left.key if node.left else 'none'}, right {node.right.key if node.right else 'none'}"
        lines.append(line + (", red" if node.red else ", black") if kind == "red-black" else line)
    return lines


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, each with its whitespace
    runs collapsed to one space; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [" ".join(line.split()) for line in blocks[-1].splitlines() if line.strip()]


def check_tree(run, expected):
    """Whether the answer's lines are exactly the expected lines."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, (got, wanted) in enumerate(zip(lines, expected), 1):
        if got != wanted:
            return {"correct": False, "reason": f"answer line {index} is {got!r}, not {wanted!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "the root, the rotation count and every node are right"}
