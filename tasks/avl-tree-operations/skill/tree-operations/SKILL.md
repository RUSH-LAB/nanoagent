---
name: tree-operations
description: Apply a sequence of insertions, deletions and undos to a binary search tree, AVL tree or left-leaning red-black tree and report the final tree and its rotations.
---

# Tree operations

People come to you with a list of whole-number keys to insert into and delete from a tree that starts empty, and want to know what the tree looks like at the end and how many rotations it took. Replay the operations exactly rather than guessing a shape in your head; a short Python script that follows the rules below is the safest way.

## Which tree

A plain or ordinary binary search tree gets no balancing at all. An AVL tree is balanced by the AVL rules below. A red-black tree means the left-leaning red-black tree (the 2-3 variant), balanced by the red-black rules below, not the textbook variant with red right links. If the request names no type, use an AVL tree and say so.

## Rules for every tree

- Apply the operations in exactly the order given. Never sort them or drop repeats: the order decides the shape.
- An operation on a group of keys described rather than listed, such as "insert 1 through 20", "delete all the even keys" or "delete every key below 50", is one insertion or deletion per key, applied in increasing key order unless the person gives another order. A group described by the keys in the tree ("every key left that is below 50") means the keys in the tree when that operation starts.
- A deletion that names a position rather than a key ("delete the root", "delete the root's left child", "delete the smallest key", "delete the largest key", "delete the 4th smallest key") deletes the key at that position in the tree as it is when that deletion runs, after every earlier operation, so "delete the root" twice deletes two different keys. If there is no node at that position, it changes nothing.
- **Undo** (a line `undo` in a log, or "undo" or "hit undo" in a request) takes back the most recent operation that has not been undone yet, so each further undo goes one operation further back. It puts the tree back exactly as it was before that operation, every node's place and color, never by running the opposite insertion or deletion. An operation that changed nothing, including a positional deletion with no node at that position, is still an operation: undoing it changes nothing but uses up that undo. A group is one operation per key, so an undo right after a group takes back only its last key's insertion or deletion, not the whole group. An undo with nothing left to take back changes nothing. An undo is not itself an operation that a later undo takes back.
- Inserting a key already in the tree changes nothing. Deleting a key not in the tree changes nothing. Neither counts as an error, and neither rotates anything.
- Smaller keys go left, larger keys go right.
- Deleting a node with no children removes it. Deleting a node with one child puts that child in its place.
- Deleting a node with two children replaces its key with its in-order successor, the smallest key in its right subtree, and then deletes that successor from the right subtree. Always the successor, never the largest key on the left.

## AVL rules

- The height of an empty subtree is 0 and of a single node is 1. A node's balance is its left subtree's height minus its right subtree's height.
- After an insertion or deletion, walk back up from where the tree changed to the root and rebalance every node on the way, since a deletion may need fixing at several ancestors:
  - If the balance is above 1: if the left child's balance is below 0, first rotate the left child left; then rotate the node right.
  - If the balance is below -1: if the right child's balance is above 0, first rotate the right child right; then rotate the node left.
- So a heavy child whose balance is exactly 0 takes a single rotation, not a double one.

## Red-black rules

An empty link counts as black, and a new node is red. The steps below decide every rotation, so follow them exactly.

- **Turn** a node left or right: rotate it, give the node that comes up the turned node's old color, and make the turned node red.
- **Flip** a node: switch the color of the node and of each of its two children, red to black and black to red.
- **Fix** a node, in this order: if its right child is red (and, during an insertion only, its left child is not red), turn it left; then if its left child and that child's left child are both red, turn it right; then if both its children are red, flip it.
- **Insert**: an empty link becomes a new red node with the key. Otherwise go left if the key is smaller than the node's key and right if larger, then fix the node on the way back up (the insertion form of fix).
- **Move red left**: flip the node; if its right child's left child is red, turn the right child right, turn the node left, and flip the node.
- **Move red right**: flip the node; if its left child's left child is red, turn the node right and flip the node.
- **Remove the smallest** key of a subtree: if the node has no left child, remove it. Otherwise, if its left child and that child's left child are both not red, move red left; remove the smallest from the left subtree; fix the node.
- **Delete** a key from a node:
  1. If the key is smaller than the node's key: if its left child and that child's left child are both not red, move red left; then delete from the left subtree.
  2. Otherwise: if the left child is red, turn the node right. Then if the key equals the node's key and the node has no right child, remove the node. Otherwise, if its right child and that child's left child are both not red, move red right. Then if the key equals the node's key, copy its in-order successor's key into it (it keeps its color) and remove the smallest of its right subtree; otherwise delete from the right subtree.
  3. Fix the node on the way back up.
- Before a deletion starts, if neither child of the root is red, make the root red. After every insertion or deletion, make the root black if any tree is left.

## Counting rotations

Count every single rotation over all the operations. A double rotation counts as two. Rotations made by an operation that is later undone still count: undo never lowers the count, and an undo itself makes no rotation. Color changes are not rotations. A plain binary search tree never rotates.

## Output format

Your reply may say anything first, and ends with the answer: `<answer>` on a line of its own, then `Root: ` and the final root's key (or `none` if the tree is empty), then `Rotations: ` and the total number of rotations, then one line per node of the final tree in increasing key order, `key: left L, right R`, where L and R are its children's keys or `none`, followed for a red-black tree by `, red` or `, black`, then `</answer>` on a line of its own. Nothing else goes between `<answer>` and `</answer>`.

For example, an AVL tree built by inserting 30, 20 and 10:

```
<answer>
Root: 20
Rotations: 1
10: left none, right none
20: left 10, right 30
30: left none, right none
</answer>
```

The same insertions into a red-black tree end with `10: left none, right none, black` and so on. An empty tree has no node lines, only `Root: none` and the rotation count.
