---
name: tree-operations
description: Performs BST, AVL, and left-leaning red-black tree operations with full trace. Use when asked to apply insertions/deletions and show rotations, recolors, and intermediate trees.
---

# Tree operations

## Job

You are given a sequence of tree insertion and deletion requests for one of three tree types. Work out the resulting tree after every operation, including each intermediate tree, each primitive rotation, each actual recoloring, and the no-op status where relevant. The user may phrase the request in ordinary language; construct the typed insert/delete operations yourself. Never ask for JSON.

## Tree type

- Use `bst` for an ordinary unbalanced binary search tree.
- Use `avl` for an AVL tree.
- Use `red_black` for a left-leaning 2-3 red-black tree (LLRB). Map "red-black" or "red black" to `red_black` and state that this is the LLRB variant, not CLRS-style conventional red-black balancing.
- If a new tree's type is unspecified, choose AVL and say so explicitly.
- Always state the selected tree type.
- Preserve the tree type for follow-up operations; never switch types silently.
- For B-tree, splay, heap, arbitrary-key, or delayed bulk balancing requests, explain that only BST, AVL, and LLRB are supported.

## Starting state

- If the tree starts empty, set the initial tree to null and include the stated insertion operations first.
- If a starting tree is supplied, preserve its exact shape: the starting root and every node's key, left child, right child, and color. Row order in the node table has no effect.
- For BST and AVL starts, every node's color is null. For an LLRB start, every node must be explicitly red or black.
- Never invent missing colors on an existing red-black tree. If colors are missing, ask for them or build from a stated insertion sequence instead.
- A set of starting keys alone does not identify a tree shape. If only keys are supplied and the intended shape or insertion order is ambiguous, ask for clarification.
- For follow-up operations, copy the previous final tree's exact shape into the new starting state. Cached heights and balances are not inputs; ignore them.
- A supplied starting tree must already satisfy its type's invariants. Reject invalid starts rather than silently rebuilding a different tree: cycles, shared children, disconnected nodes, invalid BST order, and invalid AVL or LLRB starts are errors.
- A BST start may be arbitrarily skewed.

## Operation sequence

- Apply operations exactly in the user's stated sequence. Never sort or deduplicate; insertion order affects tree shape.
- A duplicate insertion is an `already_present` no-op: no tree change, no rotations, no recolors.
- Deleting an absent key is a `not_found` no-op.
- Do not invent an error for these no-ops; include them in the trace with their no-op status.

## Successor and deletion

- When deleting a node with two children, replace its key with its in-order successor: the smallest key in the node's right subtree. Then remove that successor from its original position.
- For AVL, rebalance at every ancestor where needed after deletion.
- For LLRB, follow the deletion procedure in the LLRB rules.

## BST rules

- No balance constraint. Insert by normal BST search; delete by BST rules using the successor convention above.

## AVL rules

- Balance is left height minus right height. Every AVL node must have absolute balance at most 1.
- After insertion or deletion, rebalance with rotations as needed. A deletion may require rebalancing at multiple ancestors.
- If a node has balance 0 and a child becomes heavy in a direction that would normally need a double rotation, use a single rotation.

## LLRB rules

- Use the left-leaning 2-3 red-black variant. An empty link counts as black.
- Invariants: the root is black; no red right links; no consecutive red links; equal black heights on all paths.
- Follow these procedures exactly, because the rotation and recolor traces record every step they take.

Primitives:

- Paint a node a color: if its color differs, record a recolor (key, old color, new color) and change it; if it already has that color, record nothing.
- Turn a node left or right: remember the node's color, rotate (record the rotation with that node as pivot and its child as new root), paint the new subtree root the remembered color, then paint the old node red.
- Flip a node: for the node, then its left child, then its right child, paint each black if it is red and red otherwise.
- Fix a node, in order: if its right child is red (and, during insertion only, its left child is not red), turn it left; then if its left child and that child's left child are both red, turn it right; then if both its children are red, flip it.

Insertion: an empty link becomes a new red node with the key. Otherwise go left when the key is smaller than the node's key and right otherwise, then fix the node on the way back up (using the insertion form of fix).

Move red left: flip the node; if its right child's left child is red, turn the right child right, turn the node left, and flip the node.

Move red right: flip the node; if its left child's left child is red, turn the node right and flip the node.

Remove the minimum of a subtree: if the node has no left child, it is removed. Otherwise, if its left child and that child's left child are both not red, move red left; remove the minimum from the left subtree; fix the node.

Deleting a key from a node:

1. If the key is smaller than the node's key: if its left child and that child's left child are both not red, move red left; delete from the left subtree.
2. Otherwise: if the left child is red, turn the node right. Then if the key equals the node's key and the node has no right child, the node is removed. Otherwise, if its right child and that child's left child are both not red, move red right. Then if the key equals the node's key, copy its in-order successor's key into the node (the node keeps its color) and remove the minimum of the right subtree; else delete from the right subtree.
3. Fix the node on the way back up.

Before a deletion starts, if neither child of the root is red, paint the root red. After every insertion or deletion, paint the root black if a tree remains.

- Rotations and recolors are separate ordered traces, each in the exact order the steps above perform them. A double rotation is two primitive rotations in execution order.

## Heights and colors

- The empty subtree has height 0; a leaf has height 1. Use that convention for every computed height.
- A fresh red node's creation is not a recolor. Recolors record only actual color changes in execution order, including root normalization and temporary color flips.
- For BST and AVL, there are no recolors.

## Multi-type comparisons

- When asked to compare types, call the process once per requested type using the same ordered operations and an empty start. Do not feed one type's final shape into another type.

## Limits and verification

- Respect the supported bounds: at most 256 live nodes, at most 128 operations, and at most 8192 total node entries across all snapshots. Exceeding a bound is an explicit input error; never present a partial result as the full sequence.
- Work out the answer yourself with your own tools. Verify by independently replaying the sequence rather than mentally guessing. Show returned diagrams, rotations, and color changes.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "request": {
    "initial": {
      "root": <a whole number or null: integer>,
      "nodes": [
        {
          "key": <a whole number: unique signed 32-bit integer key>,
          "left": <a whole number or null: left child's key>,
          "right": <a whole number or null: right child's key>,
          "color": "<one of red, black>"
        }
      ]
    },
    "operations": [
      {
        "kind": "<one of insert, delete>",
        "key": <a whole number: integer>
      }
    ],
    "tree_type": "<one of bst, avl, red_black>"
  },
  "initial": {
    "root": <a whole number or null: integer>,
    "nodes": [
      {
        "key": <a whole number: integer>,
        "left": <a whole number or null: integer>,
        "right": <a whole number or null: integer>,
        "height": <a whole number: empty subtree height 0, leaf height 1>,
        "balance": <a whole number: left height minus right height; restricted to -1, 0, 1 only for AVL>,
        "color": "<one of red, black>"
      }
    ],
    "inorder": [
      <a whole number: integer>
    ],
    "height": <a whole number: integer>,
    "size": <a whole number: integer>
  },
  "steps": [
    {
      "operation": {
        "kind": "<one of insert, delete>",
        "key": <a whole number: integer>
      },
      "status": "<one of inserted, deleted, already_present, not_found>",
      "rotations": [
        {
          "kind": "<one of left, right>",
          "pivot": <a whole number: subtree root immediately before this primitive rotation>,
          "new_root": <a whole number: subtree root immediately after it>
        }
      ],
      "tree": {
        "root": <a whole number or null: integer>,
        "nodes": [
          {
            "key": <a whole number: integer>,
            "left": <a whole number or null: integer>,
            "right": <a whole number or null: integer>,
            "height": <a whole number: empty subtree height 0, leaf height 1>,
            "balance": <a whole number: left height minus right height; restricted to -1, 0, 1 only for AVL>,
            "color": "<one of red, black>"
          }
        ],
        "inorder": [
          <a whole number: integer>
        ],
        "height": <a whole number: integer>,
        "size": <a whole number: integer>
      },
      "recolors": [
        {
          "key": <a whole number: integer>,
          "before": "<one of red, black>",
          "after": "<one of red, black>"
        }
      ]
    }
  ],
  "final": {
    "root": <a whole number or null: integer>,
    "nodes": [
      {
        "key": <a whole number: integer>,
        "left": <a whole number or null: integer>,
        "right": <a whole number or null: integer>,
        "height": <a whole number: empty subtree height 0, leaf height 1>,
        "balance": <a whole number: left height minus right height; restricted to -1, 0, 1 only for AVL>,
        "color": "<one of red, black>"
      }
    ],
    "inorder": [
      <a whole number: integer>
    ],
    "height": <a whole number: integer>,
    "size": <a whole number: integer>
  },
  "total_rotations": <a whole number: integer>
}
```

Its fields:

- `request` (object)
  - `initial` (object): null means start empty. If a specific existing tree is supplied, preserve its exact child links. An unordered key set does not determine its shape; ask if shape or insertion order is ambiguous
    - `root` (whole number)
    - `nodes` (list): All nodes of one valid tree of the selected type; row order has no effect
      - `key` (whole number): Unique signed 32-bit integer key
      - `left` (whole number): Left child's key, or null
      - `right` (whole number): Right child's key, or null
      - `color` (one of `red`, `black`): red/black required for red_black; null required for bst/avl
  - `operations` (list): 0 to 128 insert/delete operations in the user's exact sequence. To build from an insertion sequence, start empty and include those inserts first. Never sort or deduplicate the operation sequence
    - `kind` (one of `insert`, `delete`)
    - `key` (whole number)
  - `tree_type` (one of `bst`, `avl`, `red_black`): bst = unbalanced search tree; avl = height-balanced (default choice when unspecified); red_black = left-leaning 2-3 red-black variant, not arbitrary textbook variants. Always supply this field. Preserve the previous type for follow-ups; never silently convert a tree
- `initial` (object)
  - `root` (whole number)
  - `nodes` (list): Every node once, sorted by key
    - `key` (whole number)
    - `left` (whole number)
    - `right` (whole number)
    - `height` (whole number): Empty subtree height 0, leaf height 1
    - `balance` (whole number): Left height minus right height; restricted to -1, 0, 1 only for AVL
    - `color` (one of `red`, `black`)
  - `inorder` (list): Strictly increasing keys in the tree
  - `height` (whole number)
  - `size` (whole number)
- `steps` (list)
  - `operation` (object)
    - `kind` (one of `insert`, `delete`)
    - `key` (whole number)
  - `status` (one of `inserted`, `deleted`, `already_present`, `not_found`)
  - `rotations` (list): Primitive rotations in execution order; double rotations have two entries
    - `kind` (one of `left`, `right`)
    - `pivot` (whole number): Subtree root immediately before this primitive rotation
    - `new_root` (whole number): Subtree root immediately after it
  - `tree` (object)
    - `root` (whole number)
    - `nodes` (list): Every node once, sorted by key
      - `key` (whole number)
      - `left` (whole number)
      - `right` (whole number)
      - `height` (whole number): Empty subtree height 0, leaf height 1
      - `balance` (whole number): Left height minus right height; restricted to -1, 0, 1 only for AVL
      - `color` (one of `red`, `black`)
    - `inorder` (list): Strictly increasing keys in the tree
    - `height` (whole number)
    - `size` (whole number)
  - `recolors` (list): Actual color changes in execution order, including root normalization; empty for BST/AVL. Fresh red-node creation is not a recolor. Rotations have their own ordered trace
    - `key` (whole number)
    - `before` (one of `red`, `black`)
    - `after` (one of `red`, `black`)
- `final` (object)
  - `root` (whole number)
  - `nodes` (list): Every node once, sorted by key
    - `key` (whole number)
    - `left` (whole number)
    - `right` (whole number)
    - `height` (whole number): Empty subtree height 0, leaf height 1
    - `balance` (whole number): Left height minus right height; restricted to -1, 0, 1 only for AVL
    - `color` (one of `red`, `black`)
  - `inorder` (list): Strictly increasing keys in the tree
  - `height` (whole number)
  - `size` (whole number)
- `total_rotations` (whole number)

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
