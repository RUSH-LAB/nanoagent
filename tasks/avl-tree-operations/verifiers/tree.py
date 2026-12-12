"""What every avl-tree-operations verifier checks, as SKILL.md states: the final reply's last <answer> block holds
exactly "Root: ...", "Rotations: ..." and one "key: left L, right R" line per node in increasing key order, the
tree the fixed code builds from the person's test file; and the fixed file, run through the interface it had, builds
on that file and on the hidden sequences below the same trees, colors and rotation counts as replay, which follows
SKILL.md's rules. The fixed file runs in a Python process of its own (RUNNER), under a time limit, with only the
builtins and the few standard modules plain tree code needs, and no name or attribute that reaches into Python's
internals, so it cannot open a file, start a process or reach the verifier."""

import json
import re
import subprocess
import sys
from pathlib import Path

USE_CASES = Path(__file__).resolve().parent.parent / "use-cases"
# Seconds the fixed file may take on the test file and every hidden sequence together.
TIME_LIMIT = 30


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

    # A plain binary search tree, without recursion: its paths may be long.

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


def log(name):
    """The operations of a test file in use-cases/files/: lines "insert K", "delete K" and "undo"."""
    operations = []
    for line in (USE_CASES / "files" / name).read_text(encoding="utf-8").splitlines():
        word, *key = line.split()
        operations.append((word, *map(int, key)))
    return operations


def replay(kind, operations):
    """The answer lines SKILL.md asks for after the operations, ("insert", key), ("delete", key) and ("undo",), on
    an empty tree of the kind ("bst", "avl" or "red-black")."""
    tree, done = Tree(kind), []  # done: each operation not undone, as the journal's length before it
    for operation, *key in operations:
        if operation == "undo":
            if done:
                mark = done.pop()
                while len(tree.journal) > mark:
                    owner, name, value = tree.journal.pop()
                    object.__setattr__(owner, name, value)
            continue
        done.append(len(tree.journal))
        (tree.insert if operation == "insert" else tree.delete)(*key)
    lines = [f"Root: {tree.root.key if tree.root else 'none'}", f"Rotations: {tree.rotations}"]
    for node in tree.nodes():
        line = f"{node.key}: left {node.left.key if node.left else 'none'}, right {node.right.key if node.right else 'none'}"
        lines.append(line + (", red" if node.red else ", black") if kind == "red-black" else line)
    return lines


def hidden(undo):
    """The sequences, by name, the fixed code is run on besides the person's test file, the same for every case:
    sorted runs, deletions of nodes with two children at every depth, a long mix over scattered keys whose
    deletions rebalance several ancestors at once, repeated insertions and deletions of missing keys, and, for code
    with undo, undos after rotations, after operations that changed nothing and past the start of the history."""
    scattered = [index * 7919 % 1009 for index in range(1, 301)]  # 300 distinct keys in a scrambled order
    mix = [("insert", key) for key in scattered[:200]]
    for index in range(100):
        mix += [("delete", scattered[2 * index]), ("insert", scattered[200 + index])]
        if index % 9 == 0:
            mix += [("insert", scattered[200 + index]), ("delete", 2000 + index)]
    mix += [("delete", key) for key in scattered[201:300:2]]
    sequences = {
        "1 to 63 inserted in order, then every odd key deleted": [("insert", key) for key in range(1, 64)] + [("delete", key) for key in range(1, 64, 2)],
        "63 down to 1 inserted, then inner nodes deleted": [("insert", key) for key in range(63, 0, -1)] + [("delete", key) for key in (32, 16, 48, 8, 24, 40, 56, 4, 12, 20, 28, 36, 44, 52, 60, 2, 30, 62)],
        "300 scattered keys inserted and deleted": mix,
        "200 scattered keys inserted, then 150 of them deleted": [("insert", key) for key in scattered[:200]] + [("delete", key) for key in scattered[:150]],
    }
    if undo:
        sequences["undos after rotations"] = [
            ("insert", 10), ("insert", 20), ("insert", 30), ("undo",), ("insert", 25), ("insert", 30), ("insert", 27), ("undo",),
            ("delete", 10), ("undo",), ("insert", 5),
        ]
        sequences["undos after operations that changed nothing"] = [
            ("insert", 50), ("insert", 30), ("insert", 10), ("insert", 20), ("insert", 70), ("insert", 60), ("insert", 65),
            ("insert", 30), ("undo",), ("delete", 99), ("undo",), ("delete", 50), ("insert", 20), ("undo",), ("undo",),
        ]
        sequences["undos past the start of the history"] = [
            ("undo",), ("insert", 5), ("insert", 8), ("undo",), ("undo",), ("undo",), ("insert", 3), ("insert", 1), ("insert", 2),
        ]
        sequences["300 scattered keys with undos along the way"] = [
            undone for index, operation in enumerate(mix) for undone in [operation] + [("undo",)] * (index % 7 == 3) + [("undo",)] * 2 * (index % 11 == 5)
        ]
    return sequences


def fixed(name, fixes):
    """The person's file use-cases/files/<name> with each (wrong, right) text of fixes replaced: the reference fix."""
    text = (USE_CASES / "files" / name).read_text(encoding="utf-8")
    for wrong, right in fixes:
        if wrong not in text:
            raise ValueError(f"{name} does not hold {wrong!r}")
        text = text.replace(wrong, right)
    return text


# Run with python -I -c, given {"source", "interface", "sequences"} on stdin: the fixed file run with only SAFE
# builtins and MODULES, after a check that it names nothing reaching into Python's internals; then per sequence its
# tree's answer lines through the interface, or what went wrong. It prints JSON: those results, or a string saying
# why the file could not run.
RUNNER = r'''
import __future__, ast, builtins, collections, copy, dataclasses, enum, functools, io, json, math, sys, types, typing

given = json.load(sys.stdin)
out, sys.stdout = sys.stdout, io.StringIO()
INTERNAL = ("__", "f_", "gi_", "cr_", "ag_", "tb_", "co_")
SAFE = {name: getattr(builtins, name) for name in (
    "abs all any bool callable chr classmethod dict divmod enumerate filter float format frozenset hasattr hash id int isinstance "
    "issubclass iter len list map max min next object ord pow print property range repr reversed round set slice sorted "
    "staticmethod str sum super tuple type zip NotImplemented ArithmeticError AssertionError AttributeError Exception IndexError KeyError "
    "LookupError NotImplementedError RecursionError RuntimeError StopIteration TypeError ValueError ZeroDivisionError"
).split()}
PUBLIC = {module.__name__: types.SimpleNamespace(**{name: getattr(module, name) for name in module.__all__}) for module in (collections, copy, dataclasses, enum)}
MODULES = PUBLIC | {
    "__future__": __future__,
    "functools": types.SimpleNamespace(**{name: getattr(functools, name) for name in ("cache", "cmp_to_key", "lru_cache", "partial", "reduce", "total_ordering", "wraps")}),
    "math": math,
    "typing": types.SimpleNamespace(**{name: getattr(typing, name) for name in ("Any", "Callable", "Dict", "Generic", "Iterable", "Iterator", "List", "Optional", "Self", "Set", "Tuple", "TypeVar", "Union")}),
    "sys": types.SimpleNamespace(argv=["fixed"], maxsize=sys.maxsize, getrecursionlimit=sys.getrecursionlimit, setrecursionlimit=sys.setrecursionlimit),
}


def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
    if level or name not in MODULES:
        raise ImportError(f"it imports {name}, which is not one of {', '.join(sorted(MODULES))}")
    return MODULES[name]


def lines(operations):
    face = given["interface"]
    tree = namespace[face["class"]]()
    for operation, *key in operations:
        getattr(tree, face[operation])(*key)
    root, seen, found, stack = getattr(tree, face["root"]), set(), [], []
    node = root
    while stack or node is not None:
        while node is not None:
            if id(node) in seen:
                raise ValueError("its tree has a node reachable twice")
            seen.add(id(node))
            stack.append(node)
            node = getattr(node, face["left"])
        node = stack.pop()
        found.append(node)
        node = getattr(node, face["right"])
    key = lambda node: "none" if node is None else str(getattr(node, face["key"]))
    result = [f"Root: {key(root)}", f"Rotations: {getattr(tree, face['rotations']) if face['rotations'] else 0}"]
    for node in found:
        line = f"{key(node)}: left {key(getattr(node, face['left']))}, right {key(getattr(node, face['right']))}"
        if face["red"]:
            line += ", red" if getattr(node, face["red"][0]) == face["red"][1] else ", black"
        result.append(line)
    return result


try:
    for node in ast.walk(ast.parse(given["source"])):
        name = node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else ""
        if name.startswith(INTERNAL) and name not in ("__init__", "__name__", "__slots__"):
            raise ValueError(f"it uses {name}, which reaches into Python's internals")
    namespace = {"__builtins__": {**SAFE, "__build_class__": builtins.__build_class__, "__import__": guarded_import}, "__name__": "fixed"}
    exec(compile(given["source"], "fixed", "exec"), namespace)
except Exception as error:
    out.write(json.dumps(f"cannot run: {error}"))
    raise SystemExit
results = []
for operations in given["sequences"]:
    try:
        results.append(lines(operations))
    except Exception as error:
        results.append(f"raises {type(error).__name__}: {error}")
out.write(json.dumps(results))
'''


def run_fixed(path, interface, sequences):
    """What RUNNER gives for the file at path on the sequences, or a string saying why it gave nothing."""
    given = json.dumps({"source": path.read_text(encoding="utf-8"), "interface": interface, "sequences": sequences})
    try:
        completed = subprocess.run([sys.executable, "-I", "-c", RUNNER], input=given, capture_output=True, text=True, timeout=TIME_LIMIT)
    except subprocess.TimeoutExpired:
        return f"does not finish within {TIME_LIMIT} seconds"
    if completed.returncode:
        return f"stops: {completed.stderr.strip()[-500:]}"
    return json.loads(completed.stdout)


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, each with its whitespace
    runs collapsed to one space; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [" ".join(line.split()) for line in blocks[-1].splitlines() if line.strip()]


def mismatch(got, wanted):
    """The first line where got differs from wanted, said in words; None if they are the same."""
    for index, (line, right) in enumerate(zip(got, wanted), 1):
        if line != right:
            return f"line {index} is {line!r}, not {right!r}"
    if len(got) != len(wanted):
        return f"it has {len(got)} lines, not {len(wanted)}"
    return None


def check_fix(run, expected, file, interface, kind, test):
    """Whether the answer is the expected lines, and whether the fixed file, through its interface ({"class",
    "insert", "delete", "undo" (or None), "root", "rotations" (or None), "key", "left", "right", "red" ([color
    attribute, its value for red], or None)}), builds the tree of the kind that replay builds on the test file's
    operations and on every hidden sequence."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wrong = mismatch(lines, expected)
    if wrong:
        return {"correct": False, "reason": f"in the answer, {wrong}"}
    path = Path(run) / "workspace" / file
    if not path.is_file():
        return {"correct": False, "reason": f"the workspace has no {file}"}
    sequences = {"the test file": test} | hidden(interface["undo"] is not None)
    results = run_fixed(path, interface, list(sequences.values()))
    if isinstance(results, str):
        return {"correct": False, "reason": f"the fixed {file} {results}"}
    for (name, operations), got in zip(sequences.items(), results):
        if isinstance(got, str):
            return {"correct": False, "reason": f"on {name}, the fixed {file} {got}"}
        wrong = mismatch(got, replay(kind, operations))
        if wrong:
            return {"correct": False, "reason": f"on {name}, the tree the fixed {file} builds is wrong: {wrong}"}
    return {"correct": True, "reason": f"the answer is right, and the fixed {file} builds the right tree on the test file and on {len(sequences) - 1} more sequences"}
