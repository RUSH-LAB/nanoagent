"""Use case 003 of avl-tree-operations."""

from tree import check_tree

EXPECTED = [
    "Root: 494",
    "Rotations: 0",
    "494: left none, right 592",
    "592: left none, right 680",
    "680: left none, right 1476",
    "1476: left none, right 2578",
    "2578: left none, right 4474",
    "3703: left none, right none",
    "4474: left 3703, right 5604",
    "5604: left none, right 5686",
    "5686: left none, right 7626",
    "7237: left none, right none",
    "7626: left 7237, right 8070",
    "8070: left none, right 8445",
    "8445: left none, right 9092",
    "9092: left none, right 10504",
    "9435: left none, right none",
    "10504: left 9435, right 10700",
    "10700: left none, right 10780",
    "10780: left none, right 10858",
    "10858: left none, right 10980",
    "10980: left none, right 11166",
    "11166: left none, right 11898",
    "11898: left none, right none",
]


def check(run):
    return check_tree(run, EXPECTED)
