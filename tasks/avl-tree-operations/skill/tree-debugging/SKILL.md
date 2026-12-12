---
name: tree-debugging
description: Find and fix the bug in someone's binary search tree, AVL tree or left-leaning red-black tree code, with or without undo, that builds the wrong tree on a test file.
---

# Debugging tree code

People bring you their own tree code, usually a course assignment, because it builds a different tree than it should on a test file of operations: their partner's code or the posted answer disagrees with it. Find the bug, fix it in their file, and tell them the tree the fixed code builds from the test file.

## How to find the bug

1. Read their code first: how a node holds its key, children and color, where rotations are counted, and how undo keeps what it needs.
2. Write your own reference from the rules below, as a separate script of yours, and replay the test file through both their code and yours. Compare after every operation, not only at the end: the root, every node's children and color, and the rotation count. The first operation where they differ points at the bug: an insertion, a deletion of a node with no, one or two children, a rebalance, a color flip or an undo.
3. Fix the code that is wrong, in their style. Don't rewrite their tree or change how it is used: they have other code and tests that call it.
4. Check the fixed code against your reference on more than the test file, since a fix that only makes the test file come out right usually breaks something else: keys inserted in increasing and in decreasing order, deletions of nodes with two children at every depth, long mixes of insertions and deletions that rebalance several ancestors at once, keys inserted twice and deletions of keys that aren't there, and, if the code has undo, undos right after rotations, after operations that changed nothing and past the first operation.

The test file has one operation per line: `insert K`, `delete K` or `undo`.

## The rules the code must follow, summarized

### Every tree

- Operations apply in exactly the order given.
- Inserting a key already in the tree changes nothing, and deleting a key not in the tree changes nothing. Neither is an error, and neither rotates anything.
- Smaller keys go left, larger keys go right.
- Deleting a node with no children removes it. Deleting a node with one child puts that child in its place.
- Deleting a node with two children replaces its key with its in-order successor, the smallest key in its right subtree, and then deletes that successor from the right subtree. Always the successor, never the largest key on the left.
- **Undo** takes back the most recent operation that has not been undone yet, so each further undo goes one operation further back. It puts the tree back exactly as it was before that operation, every node's place and color, never by running the opposite insertion or deletion. An operation that changed nothing is still an operation: undoing it changes nothing but uses up that undo. An undo with nothing left to take back changes nothing. An undo is not itself an operation that a later undo takes back.
- A plain binary search tree gets no balancing at all.

### AVL trees

- The height of an empty subtree is 0 and of a single node is 1. A node's balance is its left subtree's height minus its right subtree's height.
- After an insertion or deletion, walk back up from where the tree changed to the root and rebalance every node on the way, since a deletion may need fixing at several ancestors:
  - If the balance is above 1: if the left child's balance is below 0, first rotate the left child left; then rotate the node right.
  - If the balance is below -1: if the right child's balance is above 0, first rotate the right child right; then rotate the node left.
- So a heavy child whose balance is exactly 0 takes a single rotation, not a double one.

### Left-leaning red-black trees

A red-black tree here is the left-leaning red-black tree (the 2-3 variant), not the textbook variant with red right links. An empty link counts as black, and a new node is red. The steps below decide every rotation.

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

### Counting rotations

Every single rotation counts, over all the operations; a double rotation counts as two. Rotations made by an operation that is later undone still count: undo never lowers the count, and an undo itself makes no rotation. Color changes are not rotations. A plain binary search tree never rotates.

## Output format

**The fix** goes into the person's code file itself, at the same path in the workspace. Keep how it is used: every class, method and function keeps its name and parameters, nodes keep the attributes that hold their key, children and color, the tree keeps the attribute that counts rotations, and undo is called as before. Leave every other file the person gave you as it was; your own scripts may sit beside them.

The fixed file is checked by running its classes on the test file and on other operation sequences, and comparing every resulting tree, its colors and its rotation count with these rules. Its part under `if __name__ == "__main__":` is not run. The rest is run as plain Python, with Python's ordinary built-in functions but not `open`, `getattr`, `eval`, `exec` or `globals`, and no name or attribute that starts with two underscores other than `__init__`, `__name__` and `__slots__`. It may import only `collections`, `copy`, `dataclasses`, `enum`, `math`, `__future__`, from `functools` only `cache`, `cmp_to_key`, `lru_cache`, `partial`, `reduce`, `total_ordering` and `wraps`, from `typing` only its type names (`Optional`, `List`, `Dict` and the like), and from `sys` only `argv`, `maxsize` and the recursion limit. It must finish the test file and the other sequences, a few thousand operations, within 30 seconds.

**Your reply** may say anything first (what the bug was and how you fixed it), and ends with the tree the fixed code builds from the test file: `<answer>` on a line of its own, then `Root: ` and the final root's key (or `none` if the tree is empty), then `Rotations: ` and the total number of rotations, then one line per node of the final tree in increasing key order, `key: left L, right R`, where L and R are its children's keys or `none`, followed for a red-black tree by `, red` or `, black`, then `</answer>` on a line of its own. Nothing else goes between `<answer>` and `</answer>`.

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
