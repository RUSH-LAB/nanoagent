"""Left-leaning red-black BST (Sedgewick & Wayne, section 3.3), with undo."""

import copy
import sys

RED = True
BLACK = False


class Node:
    def __init__(self, key, color):
        self.key = key
        self.left = None
        self.right = None
        self.color = color


def is_red(x):
    if x is None:
        return False
    return x.color == RED


class RedBlackBST:
    def __init__(self):
        self.root = None
        self.rotations = 0
        self._saved = []

    def contains(self, key):
        x = self.root
        while x is not None:
            if key < x.key:
                x = x.left
            elif key > x.key:
                x = x.right
            else:
                return True
        return False

    # ----- rotations and color flip -----

    def rotate_left(self, h):
        x = h.right
        h.right = x.left
        x.left = h
        x.color = h.color
        h.color = RED
        self.rotations += 1
        return x

    def rotate_right(self, h):
        x = h.left
        h.left = x.right
        x.right = h
        x.color = h.color
        h.color = RED
        self.rotations += 1
        return x

    def flip_colors(self, h):
        h.color = not h.color
        h.left.color = not h.left.color
        h.right.color = not h.right.color

    # ----- insertion -----

    def put(self, key):
        self._saved.append(copy.deepcopy(self.root))
        if self.contains(key):
            return
        self.root = self._put(self.root, key)
        self.root.color = BLACK

    def _put(self, h, key):
        if h is None:
            return Node(key, RED)
        if key < h.key:
            h.left = self._put(h.left, key)
        else:
            h.right = self._put(h.right, key)
        if is_red(h.left) and is_red(h.right):
            self.flip_colors(h)
        if is_red(h.right) and not is_red(h.left):
            h = self.rotate_left(h)
        if is_red(h.left) and is_red(h.left.left):
            h = self.rotate_right(h)
        return h

    # ----- deletion -----

    def _balance(self, h):
        if is_red(h.right):
            h = self.rotate_left(h)
        if is_red(h.left) and is_red(h.left.left):
            h = self.rotate_right(h)
        if is_red(h.left) and is_red(h.right):
            self.flip_colors(h)
        return h

    def _move_red_left(self, h):
        self.flip_colors(h)
        if is_red(h.right.left):
            h.right = self.rotate_right(h.right)
            h = self.rotate_left(h)
            self.flip_colors(h)
        return h

    def _move_red_right(self, h):
        self.flip_colors(h)
        if is_red(h.left.left):
            h = self.rotate_right(h)
            self.flip_colors(h)
        return h

    def _min(self, h):
        while h.left is not None:
            h = h.left
        return h

    def _delete_min(self, h):
        if h.left is None:
            return None
        if not is_red(h.left) and not is_red(h.left.left):
            h = self._move_red_left(h)
        h.left = self._delete_min(h.left)
        return self._balance(h)

    def delete(self, key):
        self._saved.append(copy.deepcopy(self.root))
        if not self.contains(key):
            return
        if not is_red(self.root.left) and not is_red(self.root.right):
            self.root.color = RED
        self.root = self._delete(self.root, key)
        if self.root is not None:
            self.root.color = BLACK

    def _delete(self, h, key):
        if key < h.key:
            if not is_red(h.left) and not is_red(h.left.left):
                h = self._move_red_left(h)
            h.left = self._delete(h.left, key)
        else:
            if is_red(h.left):
                h = self.rotate_right(h)
            if key == h.key and h.right is None:
                return None
            if not is_red(h.right) and not is_red(h.right.left):
                h = self._move_red_right(h)
            if key == h.key:
                h.key = self._min(h.right).key
                h.right = self._delete_min(h.right)
            else:
                h.right = self._delete(h.right, key)
        return self._balance(h)

    # ----- undo -----

    def undo(self):
        if self._saved:
            self.root = self._saved.pop()


def show(h, indent=""):
    if h is None:
        return
    show(h.right, indent + "      ")
    print(indent + str(h.key) + ("(R)" if is_red(h) else "(B)"))
    show(h.left, indent + "      ")


if __name__ == "__main__":
    st = RedBlackBST()
    with open(sys.argv[1]) as f:
        for line in f:
            words = line.split()
            if not words:
                continue
            if words[0] == "insert":
                st.put(int(words[1]))
            elif words[0] == "delete":
                st.delete(int(words[1]))
            elif words[0] == "undo":
                st.undo()
    show(st.root)
    print("rotations:", st.rotations)
