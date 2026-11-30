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
- For LLRB, move red links toward the deletion path before descending, then restore left-leaning form on the way up.

## BST rules

- No balance constraint. Insert by normal BST search; delete by BST rules using the successor convention above.

## AVL rules

- Balance is left height minus right height. Every AVL node must have absolute balance at most 1.
- After insertion or deletion, rebalance with rotations as needed. A deletion may require rebalancing at multiple ancestors.
- If a node has balance 0 and a child becomes heavy in a direction that would normally need a double rotation, use a single rotation.

## LLRB rules

- Use the left-leaning 2-3 red-black variant.
- Invariants: the root is black; no red right links; no consecutive red links; equal black heights on all paths.
- Insertion creates a new red leaf, then repairs on the way back up:
  - left-rotate a right red link;
  - right-rotate consecutive left red links;
  - flip colors to split temporary 4-nodes.
- Deletion moves red links toward the deletion path before descending, then restores left-leaning form on ascent.
- Normalize the root to black after every operation. Root recolors are actual recolors and are included in the recolor trace.
- Rotations and recolors are separate ordered traces. A double rotation is two primitive rotations in execution order.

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

Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "request": {
    "initial": {
      "root": "<integer>",
      "nodes": [
        {
          "key": "<unique signed 32-bit integer key>",
          "left": "<left child's key, or null>",
          "right": "<right child's key, or null>",
          "color": "<one of red, black>"
        }
      ]
    },
    "operations": [
      {
        "kind": "<one of insert, delete>",
        "key": "<integer>"
      }
    ],
    "tree_type": "<one of bst, avl, red_black>"
  },
  "initial": {
    "root": "<integer>",
    "nodes": [
      {
        "key": "<integer>",
        "left": "<integer>",
        "right": "<integer>",
        "height": "<empty subtree height 0, leaf height 1>",
        "balance": "<left height minus right height; restricted to -1, 0, 1 only for AVL>",
        "color": "<one of red, black>"
      }
    ],
    "inorder": [
      "<integer>"
    ],
    "height": "<integer>",
    "size": "<integer>"
  },
  "steps": [
    {
      "operation": {
        "kind": "<one of insert, delete>",
        "key": "<integer>"
      },
      "status": "<one of inserted, deleted, already_present, not_found>",
      "rotations": [
        {
          "kind": "<one of left, right>",
          "pivot": "<subtree root immediately before this primitive rotation>",
          "new_root": "<subtree root immediately after it>"
        }
      ],
      "tree": {
        "root": "<integer>",
        "nodes": [
          {
            "key": "<integer>",
            "left": "<integer>",
            "right": "<integer>",
            "height": "<empty subtree height 0, leaf height 1>",
            "balance": "<left height minus right height; restricted to -1, 0, 1 only for AVL>",
            "color": "<one of red, black>"
          }
        ],
        "inorder": [
          "<integer>"
        ],
        "height": "<integer>",
        "size": "<integer>"
      },
      "recolors": [
        {
          "key": "<integer>",
          "before": "<one of red, black>",
          "after": "<one of red, black>"
        }
      ]
    }
  ],
  "final": {
    "root": "<integer>",
    "nodes": [
      {
        "key": "<integer>",
        "left": "<integer>",
        "right": "<integer>",
        "height": "<empty subtree height 0, leaf height 1>",
        "balance": "<left height minus right height; restricted to -1, 0, 1 only for AVL>",
        "color": "<one of red, black>"
      }
    ],
    "inorder": [
      "<integer>"
    ],
    "height": "<integer>",
    "size": "<integer>"
  },
  "total_rotations": "<integer>"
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
