"""The verifier's own Law 77 scoring and matchpointing, independent of src/plugin/scoring.py: a contract is read
by peeling its doubling off the end, tricks and undertricks are counted one at a time, and matchpoints
compare every pair of tables. Each score comes with a line saying how it is made up."""

TRICK = {"C": 20, "D": 20, "H": 30, "S": 30, "NT": 30}
FIRST_NT_TRICK = 40
DOUBLING = ("", "doubled", "redoubled")


def parse(contract):
    """(level, strain, doubling 0/1/2) from a contract such as 4SX; None when passed out."""
    if contract == "PASS":
        return None
    doubling = 0
    while contract.endswith("X"):
        contract = contract[:-1]
        doubling += 1
    return int(contract[0]), contract[1:], doubling


def contracted_points(level, strain, doubling):
    """The trick score: each of the level's tricks at its value, then doubled or redoubled."""
    points = 0
    for trick in range(1, level + 1):
        points += FIRST_NT_TRICK if strain == "NT" and trick == 1 else TRICK[strain]
    return points * (1, 2, 4)[doubling]


def overtrick_points(strain, doubling, vulnerable):
    """What one overtrick earns."""
    if doubling == 0:
        return TRICK[strain]
    return (200 if vulnerable else 100) * doubling


def undertrick_points(which, doubling, vulnerable):
    """What the ``which``-th undertrick (1, 2, ...) costs the declaring side."""
    if doubling == 0:
        return 100 if vulnerable else 50
    if vulnerable:
        cost = 200 if which == 1 else 300
    else:
        cost = 100 if which == 1 else 200 if which <= 3 else 300
    return cost * doubling


def score(found, vul):
    """(N-S's score, how it is made up) for one result (a get_board view) on a board with vulnerability ``vul``."""
    parsed = parse(found["c"])
    if parsed is None:
        return 0, "passed out: 0"
    level, strain, doubling = parsed
    side = "N-S" if found["by"] in ("N", "S") else "E-W"
    vulnerable = vul == "Both" or vul == side.replace("-", "")
    state = "vul" if vulnerable else "not vul"
    needed = level + 6
    if found["tk"] < needed:
        costs = [undertrick_points(which, doubling, vulnerable) for which in range(1, needed - found["tk"] + 1)]
        points = sum(costs)
        winners = "E-W" if side == "N-S" else "N-S"
        line = (
            f"{found['c']} by {found['by']} -{len(costs)}, {state}: {'+'.join(map(str, costs))} = {points} to {winners}"
        )
        return (points if winners == "N-S" else -points), line
    tricks = contracted_points(level, strain, doubling)
    parts = [(tricks, "tricks")]
    extra = found["tk"] - needed
    if extra:
        parts.append(
            (extra * overtrick_points(strain, doubling, vulnerable), f"for {extra} overtrick{'s' * (extra > 1)}")
        )
    if tricks >= 100:
        parts.append((500 if vulnerable else 300, "game"))
    else:
        parts.append((50, "part-score"))
    if level == 6:
        parts.append((750 if vulnerable else 500, "small slam"))
    if level == 7:
        parts.append((1500 if vulnerable else 1000, "grand slam"))
    if doubling:
        parts.append((50 * doubling, f"for making it {DOUBLING[doubling]}"))
    points = sum(value for value, _ in parts)
    made = f"+{extra}" if extra else "="
    shown = " + ".join(f"{value} {name}" for value, name in parts)
    line = f"{found['c']}{made} by {found['by']}, {state}: {shown} = {points} to {side}"
    return (points if side == "N-S" else -points), line


def matchpoints(scores):
    """Each table's N-S matchpoints: against every other table, 1 when it scored more, 0.5 when the same."""
    return [
        sum((1.0 if other < mine else 0.5 if other == mine else 0.0) for j, other in enumerate(scores) if j != i) + 0.0
        for i, mine in enumerate(scores)
    ]


def expected(results, vul):
    """(the correct plain rows, how each table's score is made up) for a board's results (get_board views, in
    table order)."""
    scored = [score(found, vul) for found in results]
    scores = [points for points, _ in scored]
    top = len(results) - 1
    rows = [
        {"table": found["t"], "ns_score": points, "ns_mp": mine, "ew_mp": top - mine}
        for found, points, mine in zip(results, scores, matchpoints(scores))
    ]
    return rows, [line for _, line in scored]
