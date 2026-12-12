"""CS 225 project 2: AVL tree with undo.

Usage: python avl.py ops.txt
"""

import copy
import sys


class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1


class AVLTree:
    def __init__(self):
        self.root = None
        self.rotations = 0
        self.history = []  # snapshots of the root before each operation

    # ---------- helpers ----------

    def _height(self, node):
        return node.height if node else 0

    def _balance(self, node):
        return self._height(node.left) - self._height(node.right)

    def _update(self, node):
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _rotate_right(self, y):
        x = y.left
        y.left = x.right
        x.right = y
        self._update(y)
        self._update(x)
        self.rotations += 1
        return x

    def _rotate_left(self, x):
        y = x.right
        x.right = y.left
        y.left = x
        self._update(x)
        self._update(y)
        self.rotations += 1
        return y

    def _rebalance(self, node):
        self._update(node)
        balance = self._balance(node)
        if balance > 1:
            if self._balance(node.left) < 0:
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if balance < -1:
            if self._balance(node.right) > 0:
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        return node

    # ---------- operations ----------

    def insert(self, key):
        self.history.append(copy.deepcopy(self.root))
        self.root = self._insert(self.root, key)

    def _insert(self, node, key):
        if node is None:
            return Node(key)
        if key < node.key:
            node.left = self._insert(node.left, key)
        elif key > node.key:
            node.right = self._insert(node.right, key)
        else:
            return node
        return self._rebalance(node)

    def delete(self, key):
        self.history.append(copy.deepcopy(self.root))
        self.root = self._delete(self.root, key)

    def _delete(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            pred = node.left
            while pred.right is not None:
                pred = pred.right
            node.key = pred.key
            node.left = self._delete(node.left, pred.key)
        return self._rebalance(node)

    def undo(self):
        if self.history:
            self.root = self.history.pop()

    # ---------- output ----------

    def print_tree(self, node=None, depth=0):
        if node is None:
            node = self.root
            if node is None:
                print("(empty)")
                return
        if node.right:
            self.print_tree(node.right, depth + 1)
        print("    " * depth + str(node.key))
        if node.left:
            self.print_tree(node.left, depth + 1)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ops.txt"
    tree = AVLTree()
    with open(path) as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "insert":
                tree.insert(int(parts[1]))
            elif parts[0] == "delete":
                tree.delete(int(parts[1]))
            elif parts[0] == "undo":
                tree.undo()
    tree.print_tree()
    print("rotations:", tree.rotations)


if __name__ == "__main__":
    main()
