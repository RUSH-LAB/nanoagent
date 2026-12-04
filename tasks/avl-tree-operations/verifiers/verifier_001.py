"""Use case 001 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 780811",
    "Rotations: 35490",
    "136037: left none, right none",
    "160331: left 136037, right none",
    "224172: left 160331, right 275636",
    "258553: left none, right none",
    "275636: left 258553, right 288614",
    "288614: left none, right none",
    "336131: left 224172, right 382450",
    "339597: left none, right none",
    "353882: left 339597, right none",
    "382450: left 353882, right 523182",
    "523182: left none, right none",
    "780811: left 336131, right 856148",
    "832551: left none, right none",
    "837852: left 832551, right 843635",
    "842255: left none, right none",
    "843635: left 842255, right none",
    "856148: left 837852, right 974234",
    "870379: left none, right none",
    "961495: left 870379, right none",
    "974234: left 961495, right 977477",
    "977477: left none, right 986896",
    "986896: left none, right none",
]


def check(run):
    return check_tree(run, EXPECTED)
