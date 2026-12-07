"""The submission's Law 77 scoring and matchpoints (src/plugin/data.py and scoring.py), unchanged: the 16-board
rotation, a contract as read from its text, each table's North-South score and its matchpoints."""

import re
from bisect import bisect_left, bisect_right
from dataclasses import dataclass

SEATS = ("N", "E", "S", "W")
# The 16-board cycle of vulnerability: board b has VULNERABILITY_CYCLE[(b - 1) % 16] and dealer SEATS[(b - 1) % 4].
VULNERABILITY_CYCLE = (
    "None", "NS", "EW", "Both", "NS", "EW", "Both", "None", "EW", "Both", "None", "NS", "Both", "None", "NS", "EW"
)  # fmt: skip
PASS = "PASS"
CONTRACT = re.compile(r"(?P<level>[1-7])(?P<strain>C|D|H|S|NT)(?P<doubling>X{0,2})")


@dataclass(frozen=True)
class Contract:
    level: int
    strain: str  # C, D, H, S or NT
    doubling: int  # 0 undoubled, 1 doubled (X), 2 redoubled (XX)


@dataclass(frozen=True)
class Play:
    """One table's result on a board."""

    table: int
    ns_pair: int
    ew_pair: int
    contract: str  # PASS, or as CONTRACT reads it
    declarer: str  # N, E, S or W; "" when passed out
    tricks: int  # won by the declarer; 0 when passed out


def rotation(number: int) -> tuple[str, str]:
    """Board ``number``'s (dealer, vulnerability) in the standard 16-board cycle."""
    return SEATS[(number - 1) % 4], VULNERABILITY_CYCLE[(number - 1) % 16]


def read_contract(text: str) -> Contract | None:
    """A contract as level, strain and doubling; None when passed out. A malformed one raises."""
    if text == PASS:
        return None
    found = CONTRACT.fullmatch(text)
    if found is None:
        raise ValueError(f"contract {text!r} is not PASS or level 1-7 + C/D/H/S/NT + optional X or XX")
    return Contract(int(found["level"]), found["strain"], len(found["doubling"]))


PER_TRICK = {"C": 20, "D": 20, "H": 30, "S": 30, "NT": 30}
NT_FIRST_TRICK_EXTRA = 10
# By doubling (0, 1, 2): what an overtrick earns not vulnerable / vulnerable (None: its trick value).
OVERTRICK = {0: (None, None), 1: (100, 200), 2: (200, 400)}
GAME = (300, 500)  # not vulnerable, vulnerable
PART_SCORE = 50
SLAM = {6: (500, 750), 7: (1000, 1500)}
INSULT = {0: 0, 1: 50, 2: 100}  # for making a doubled / redoubled contract


def made_score(contract: Contract, overtricks: int, vulnerable: bool) -> int:
    """What the declaring side scores for making ``contract`` with ``overtricks``."""
    multiplier = 2**contract.doubling
    trick_value = PER_TRICK[contract.strain]
    nt_extra = NT_FIRST_TRICK_EXTRA if contract.strain == "NT" else 0
    trick_score = (contract.level * trick_value + nt_extra) * multiplier
    overtrick_value = OVERTRICK[contract.doubling][vulnerable] or trick_value
    bonus = GAME[vulnerable] if trick_score >= 100 else PART_SCORE
    slam = SLAM[contract.level][vulnerable] if contract.level in SLAM else 0
    return trick_score + overtricks * overtrick_value + bonus + slam + INSULT[contract.doubling]


def penalty(contract: Contract, undertricks: int, vulnerable: bool) -> int:
    """What the defenders score when ``contract`` goes ``undertricks`` down."""
    if contract.doubling == 0:
        return undertricks * (100 if vulnerable else 50)
    if vulnerable:
        doubled = 200 + 300 * (undertricks - 1)
    else:
        doubled = 100 + 200 * min(undertricks - 1, 2) + 300 * max(undertricks - 3, 0)
    return doubled * contract.doubling


def ns_score(play: Play, vulnerability: str) -> int:
    """North-South's score at one table: + for N-S, - for E-W, 0 when passed out."""
    contract = read_contract(play.contract)
    if contract is None:
        return 0
    side = "NS" if play.declarer in ("N", "S") else "EW"
    vulnerable = vulnerability in ("Both", side)
    needed = contract.level + 6
    if play.tricks >= needed:
        declarer_side = made_score(contract, play.tricks - needed, vulnerable)
    else:
        declarer_side = -penalty(contract, needed - play.tricks, vulnerable)
    return declarer_side if side == "NS" else -declarer_side


def matchpoints(scores: list[int]) -> list[float]:
    """Each table's N-S matchpoints: the tables below it, plus half of those level with it but itself."""
    ordered = sorted(scores)
    found = []
    for score in scores:
        below = bisect_left(ordered, score)
        level = bisect_right(ordered, score) - below - 1
        found.append(below + level / 2)
    return found
