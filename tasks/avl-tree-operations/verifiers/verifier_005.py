"""Use case 005 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 44514",
    "Rotations: 261656",
    "2731: left none, right none, black",
    "4257: left 2731, right 10741, black",
    "10741: left none, right none, black",
    "13647: left 4257, right 28937, black",
    "14055: left none, right none, black",
    "28937: left 14055, right 34495, black",
    "34495: left none, right none, black",
    "44514: left 13647, right 78450, black",
    "49727: left none, right none, black",
    "55432: left 49727, right 63718, red",
    "63718: left none, right none, black",
    "75314: left 55432, right 76546, black",
    "76546: left none, right none, black",
    "78450: left 75314, right 89472, black",
    "81816: left none, right none, black",
    "89472: left 81816, right 89723, black",
    "89723: left none, right none, black",
]


def check(run):
    return check_tree(run, EXPECTED)
