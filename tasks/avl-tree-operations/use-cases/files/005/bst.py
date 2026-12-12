import sys


class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None


def copy_tree(node):
    if node is None:
        return None
    new = Node(node.data)
    new.left = copy_tree(node.left)
    new.right = copy_tree(node.right)
    return new


class BinarySearchTree:
    """Part 1: plain BST, no balancing. Supports undo of the last operation."""

    def __init__(self):
        self.root = None
        self.undo_stack = []

    def search(self, data):
        cur = self.root
        while cur is not None:
            if data == cur.data:
                return True
            cur = cur.left if data < cur.data else cur.right
        return False

    def insert(self, data):
        if self.search(data):
            return
        self.undo_stack.append(copy_tree(self.root))
        if self.root is None:
            self.root = Node(data)
            return
        cur = self.root
        while True:
            if data < cur.data:
                if cur.left is None:
                    cur.left = Node(data)
                    return
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = Node(data)
                    return
                cur = cur.right

    def delete(self, data):
        if not self.search(data):
            return
        self.undo_stack.append(copy_tree(self.root))
        self.root = self._delete(self.root, data)

    def _delete(self, node, data):
        if data < node.data:
            node.left = self._delete(node.left, data)
        elif data > node.data:
            node.right = self._delete(node.right, data)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            succ = node.right
            while succ.left is not None:
                succ = succ.left
            node.data = succ.data
            node.right = self._delete(node.right, succ.data)
        return node

    def undo(self):
        if self.undo_stack:
            self.root = self.undo_stack.pop()

    def preorder(self, node="start"):
        if node == "start":
            node = self.root
        if node is None:
            return []
        return [node.data] + self.preorder(node.left) + self.preorder(node.right)


def run(filename):
    tree = BinarySearchTree()
    with open(filename) as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 0:
                continue
            if parts[0] == "insert":
                tree.insert(int(parts[1]))
            elif parts[0] == "delete":
                tree.delete(int(parts[1]))
            elif parts[0] == "undo":
                tree.undo()
    return tree


if __name__ == "__main__":
    t = run(sys.argv[1] if len(sys.argv) > 1 else "operations.txt")
    print("preorder:", t.preorder())
