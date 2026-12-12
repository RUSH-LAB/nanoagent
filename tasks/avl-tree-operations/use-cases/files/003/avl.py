# AVL tree, iterative version with parent pointers (no recursion).


class Node:
    def __init__(self, key, parent=None):
        self.key = key
        self.parent = parent
        self.left = None
        self.right = None
        self.height = 1


def h(node):
    return node.height if node else 0


def update_height(node):
    node.height = 1 + max(h(node.left), h(node.right))


def balance_factor(node):
    return h(node.left) - h(node.right)


class AVLTree:
    def __init__(self):
        self.root = None
        self.rotations = 0

    def find(self, key):
        node = self.root
        while node and node.key != key:
            node = node.left if key < node.key else node.right
        return node

    def _replace_child(self, parent, old, new):
        if parent is None:
            self.root = new
        elif parent.left is old:
            parent.left = new
        else:
            parent.right = new
        if new:
            new.parent = parent

    def _rotate_left(self, x):
        y = x.right
        x.right = y.left
        if y.left:
            y.left.parent = x
        self._replace_child(x.parent, x, y)
        y.left = x
        x.parent = y
        update_height(x)
        update_height(y)
        self.rotations += 1
        return y

    def _rotate_right(self, x):
        y = x.left
        x.left = y.right
        if y.right:
            y.right.parent = x
        self._replace_child(x.parent, x, y)
        y.right = x
        x.parent = y
        update_height(x)
        update_height(y)
        self.rotations += 1
        return y

    def _retrace(self, node):
        # walk up from node to the root, fixing heights and rotating where needed
        while node:
            update_height(node)
            bf = balance_factor(node)
            if bf > 1:
                if balance_factor(node.left) < 0:
                    self._rotate_left(node.left)
                node = self._rotate_right(node)
                break
            if bf < -1:
                if balance_factor(node.right) > 0:
                    self._rotate_right(node.right)
                node = self._rotate_left(node)
                break
            node = node.parent

    def insert(self, key):
        if self.root is None:
            self.root = Node(key)
            return
        cur = self.root
        while True:
            if key == cur.key:
                return
            if key < cur.key:
                if cur.left is None:
                    cur.left = Node(key, cur)
                    break
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = Node(key, cur)
                    break
                cur = cur.right
        self._retrace(cur)

    def delete(self, key):
        node = self.find(key)
        if node is None:
            return
        if node.left and node.right:
            succ = node.right
            while succ.left:
                succ = succ.left
            node.key = succ.key
            node = succ
        child = node.left or node.right
        parent = node.parent
        self._replace_child(parent, node, child)
        self._retrace(parent)

    def items(self):
        result = []
        stack = []
        node = self.root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            result.append(node.key)
            node = node.right
        return result


if __name__ == "__main__":
    import sys

    tree = AVLTree()
    with open(sys.argv[1]) as f:
        for line in f:
            if line.startswith("insert"):
                tree.insert(int(line.split()[1]))
            elif line.startswith("delete"):
                tree.delete(int(line.split()[1]))
    print(tree.items())
    print("root", tree.root.key if tree.root else None, "rotations", tree.rotations)
