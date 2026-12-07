"""No-degenerate check for avl-tree-operations: every plausible mistake must change at least one case's answer.

Run from anywhere with: python3 degenerate.py
It imports the task's own solver (verifiers/tree.py) and replays each case with one mistake at a time."""

import importlib
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TASK / "verifiers"))
import tree  # noqa: E402

KINDS = {"001": "avl", "002": "red-black", "003": "bst", "004": "avl", "005": "red-black"}


def operations(case):
    """The case's operations as its verifier passes them to replay, captured by swapping replay out."""
    captured = {}
    real = tree.replay
    tree.replay = lambda kind, ops: captured.update(kind=kind, ops=ops) or []
    sys.modules.pop(f"verifier_{case}", None)
    importlib.import_module(f"verifier_{case}")
    tree.replay = real
    return captured["kind"], captured["ops"]


def lines(t, kind):
    out = [f"Root: {t.root.key if t.root else 'none'}", f"Rotations: {t.rotations}"]
    for node in t.nodes():
        line = f"{node.key}: left {node.left.key if node.left else 'none'}, right {node.right.key if node.right else 'none'}"
        out.append(line + (", red" if node.red else ", black") if kind == "red-black" else line)
    return out


def replay(kind, ops, mistake, tree_class=tree.Tree):
    """tree.replay, with one of the undo/group/position mistakes switched on."""
    t, done = tree_class(kind), []  # done: (journal mark, group id, operation, key, changed, rotations before)
    last_was_undo, undone = False, []
    for index, (operation, *argument) in enumerate(ops):
        if operation == "undo":
            if mistake == "undo ignored":
                continue
            if mistake == "undo redoes after undo" and last_was_undo and undone:
                operation, key = undone.pop()
                if key is not None:
                    (t.insert if operation == "insert" else t.delete)(key)
                last_was_undo = False
                continue
            while done and mistake == "undo skips no-ops" and not done[-1][4]:
                done.pop()
            if done:
                mark, group, op, key, changed, rotations_before = done.pop()
                if mistake == "undo takes whole group":
                    while done and done[-1][1] == group:
                        mark, rotations_before = done[-1][0], done.pop()[5]
                if mistake == "undo by opposite operation":
                    if changed:
                        (t.delete if op == "insert" else t.insert)(key)
                else:
                    while len(t.journal) > mark:
                        owner, name, value = t.journal.pop()
                        object.__setattr__(owner, name, value)
                    if mistake == "undo lowers rotations":
                        t.rotations = rotations_before
                undone.append((op, key))
            last_was_undo = True
            continue
        last_was_undo = False
        if operation == "delete all":
            keys = [node.key for node in t.nodes() if argument[0](node.key)]
            if mistake == "group in decreasing order":
                keys.reverse()
        elif callable(argument[0]):
            node = argument[0](t)
            keys = [node.key if node else None]
            if node is None and mistake == "missing position is no operation":
                continue
        else:
            keys = argument
        for key in keys:
            before, rotations = len(t.journal), t.rotations
            if key is not None:
                (t.insert if operation == "insert" else t.delete)(key)
            done.append((before, index, operation, key, len(t.journal) > before, rotations))
    return lines(t, kind)


# Tree-algorithm mistakes, each a subclass of the solver's Tree.


class Predecessor(tree.Tree):
    def bst_delete(self, key):
        parent, node = None, self.root
        while node.key != key:
            parent, node = node, node.left if key < node.key else node.right
        if node.left and node.right:
            parent, largest = node, node.left
            while largest.right:
                parent, largest = largest, largest.right
            node.key = largest.key
            node, child = largest, largest.left
        else:
            child = node.left or node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child

    def avl_delete(self, node, key):
        if key < node.key:
            node.left = self.avl_delete(node.left, key)
        elif key > node.key:
            node.right = self.avl_delete(node.right, key)
        else:
            if not node.left or not node.right:
                return node.left or node.right
            largest = node.left
            while largest.right:
                largest = largest.right
            node.key = largest.key
            node.left = self.avl_delete(node.left, node.key)
        return self.rebalance(node)


class DoubleOnZero(tree.Tree):
    def rebalance(self, node):
        tree.update(node)
        balance = tree.height(node.left) - tree.height(node.right)
        if balance > 1:
            if tree.height(node.left.left) - tree.height(node.left.right) <= 0:
                node.left = self.rotate_left(node.left)
            return self.rotate_right(node)
        if balance < -1:
            if tree.height(node.right.left) - tree.height(node.right.right) >= 0:
                node.right = self.rotate_right(node.right)
            return self.rotate_left(node)
        return node


class DoubleCountsOne(tree.Tree):
    def rebalance(self, node):
        tree.update(node)
        balance = tree.height(node.left) - tree.height(node.right)
        if balance > 1 and tree.height(node.left.left) - tree.height(node.left.right) < 0:
            self.rotations -= 1
        if balance < -1 and tree.height(node.right.left) - tree.height(node.right.right) > 0:
            self.rotations -= 1
        return super().rebalance(node)


class OneFixPerDeletion(tree.Tree):
    """Stops rebalancing after the first rotation of a deletion."""

    def avl_delete(self, node, key):
        top = self.depth == 0
        self.depth += 1
        if top:
            self.fixed = False
        result = super().avl_delete(node, key)
        self.depth -= 1
        return result

    def rebalance(self, node):
        if getattr(self, "fixed", False) and self.depth:
            tree.update(node)
            return node
        before = self.rotations
        node = super().rebalance(node)
        if self.depth and self.rotations > before:
            self.fixed = True
        return node

    depth = 0


class DuplicateGoesRight(tree.Tree):
    def find(self, key):
        return None if self.inserting else super().find(key)

    inserting = False

    def insert(self, key):
        self.inserting = True
        super().insert(key)
        self.inserting = False


class FlipsAreRotations(tree.Tree):
    def move_red_left(self, node):
        self.rotations += 1
        return super().move_red_left(node)

    def move_red_right(self, node):
        self.rotations += 1
        return super().move_red_right(node)


def main():
    cases = {case: operations(case) for case in KINDS}
    right = {case: tree.replay(kind, ops) for case, (kind, ops) in cases.items()}
    for case, (kind, ops) in cases.items():
        assert replay(kind, ops, None) == right[case], case
    mistakes = [
        (name, None, None)
        for name in [
            "undo ignored",
            "undo takes whole group",
            "undo by opposite operation",
            "undo skips no-ops",
            "undo lowers rotations",
            "undo redoes after undo",
            "group in decreasing order",
            "missing position is no operation",
        ]
    ]
    mistakes += [
        ("predecessor instead of successor", Predecessor, None),
        ("double rotation when heavy child is balanced", DoubleOnZero, None),
        ("double rotation counted as one", DoubleCountsOne, None),
        ("one rebalance per deletion", OneFixPerDeletion, None),
        ("duplicate insert adds a node", DuplicateGoesRight, None),
        ("move-red flips counted as rotations", FlipsAreRotations, None),
        ("no type means plain BST", None, ("004", "bst")),
        ("no type means red-black", None, ("004", "red-black")),
    ]
    failed = False
    for name, cls, retype in mistakes:
        changed = []
        for case, (kind, ops) in cases.items():
            if retype and retype[0] != case:
                continue
            if retype:
                kind = retype[1]
            if cls is DuplicateGoesRight and kind == "red-black":
                continue  # a duplicate node breaks the red-black deletion code; the BST and AVL cases decide it
            mistake = name if cls is None and retype is None else None
            got = replay(kind, ops, mistake, cls or tree.Tree)
            if got != right[case]:
                changed.append(case)
        print(f"{name}: changes {', '.join(changed) or 'NO CASE'}")
        failed |= not changed
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
