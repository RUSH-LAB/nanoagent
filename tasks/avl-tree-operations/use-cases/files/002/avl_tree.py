import sys


class TreeNode:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None
        self.h = 1


def height(node):
    if node is None:
        return 0
    return node.h


def fix_height(node):
    node.h = max(height(node.left), height(node.right)) + 1


class AVL:
    def __init__(self):
        self.root = None
        self.rotation_count = 0
        self.log = []

    def rotate_right(self, node):
        new_root = node.left
        node.left = new_root.right
        new_root.right = node
        fix_height(node)
        fix_height(new_root)
        self.rotation_count += 1
        return new_root

    def rotate_left(self, node):
        new_root = node.right
        node.right = new_root.left
        new_root.left = node
        fix_height(node)
        fix_height(new_root)
        self.rotation_count += 1
        return new_root

    def balance(self, node):
        fix_height(node)
        bf = height(node.left) - height(node.right)
        if bf > 1:
            if height(node.left.left) < height(node.left.right):
                node.left = self.rotate_left(node.left)
            node = self.rotate_right(node)
        elif bf < -1:
            if height(node.right.right) < height(node.right.left):
                node.right = self.rotate_right(node.right)
            node = self.rotate_left(node)
        return node

    def _insert(self, node, val):
        if node is None:
            return TreeNode(val)
        if val < node.val:
            node.left = self._insert(node.left, val)
        elif val > node.val:
            node.right = self._insert(node.right, val)
        else:
            return node
        return self.balance(node)

    def _min(self, node):
        while node.left:
            node = node.left
        return node

    def _remove(self, node, val):
        if node is None:
            return None
        if val < node.val:
            node.left = self._remove(node.left, val)
        elif val > node.val:
            node.right = self._remove(node.right, val)
        else:
            if node.left is None or node.right is None:
                return node.left if node.left else node.right
            succ = self._min(node.right)
            node.val = succ.val
            node.right = self._remove(node.right, succ.val)
        return self.balance(node)

    def insert(self, val):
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

    def inorder(self):
        out = []

        def walk(node):
            if node:
                walk(node.left)
                out.append(node.val)
                walk(node.right)

        walk(self.root)
        return out


if __name__ == "__main__":
    tree = AVL()
    for line in open(sys.argv[1]):
        cmd = line.split()
        if not cmd:
            continue
        if cmd[0] == "insert":
            tree.insert(int(cmd[1]))
        elif cmd[0] == "delete":
            tree.remove(int(cmd[1]))
        elif cmd[0] == "undo":
            tree.undo()
    print("root:", tree.root.val if tree.root else None)
    print("inorder:", tree.inorder())
    print("rotations:", tree.rotation_count)
