"""The student's Minesweeper replay (verifier/checks.py: neighbors, clue, reveal, initial and play_order, a move kept as
its (row, column) instead of a contract Move), and play(), which sets the case's board in the module's MINES and OPENING
before replaying: the student's board is one fixed 5 by 5 board with 4 mines, and each case's board has that shape."""


MINES = {(0, 3), (1, 4), (3, 2), (4, 4)}
OPENING = (0, 0)
CELLS = {(r, c) for r in range(5) for c in range(5)}

def neighbors(cell):
    r, c = cell
    return {(rr, cc) for rr in range(max(0, r-1), min(5, r+2)) for cc in range(max(0, c-1), min(5, c+2)) if (rr, cc) != cell}

def clue(cell):
    return len(neighbors(cell) & MINES)

def reveal(opened, cell):
    if cell not in CELLS or cell in opened:
        raise ValueError('cell is out of range or already revealed')
    if cell in MINES:
        return 'lost'
    pending = [cell]
    while pending:
        current = pending.pop()
        if current in opened:
            continue
        opened.add(current)
        if clue(current) == 0:
            pending.extend(neighbors(current) - opened - MINES)
    return 'won' if len(opened) == 21 else 'playing'

def initial():
    opened = set()
    status = reveal(opened, OPENING)
    return opened, status

def play_order(order):
    opened, status = initial()
    covered = {row * 5 + col for row, col in CELLS - opened}
    if len(order) != len(covered) or set(order) != covered:
        raise ValueError('order must contain every initially covered cell exactly once')
    history = []
    for index in order:
        cell = divmod(index, 5)
        if cell in opened:
            continue
        status = reveal(opened, cell)
        history.append(cell)
        if status != 'playing':
            return history, status
    raise ValueError('reveal order did not finish the game')


def play(mines, opening, order):
    """(the player's reveals as indices, "won" or "lost", the safe cells open at the end) for a 5 by 5 board with 4 mines."""
    global MINES, OPENING
    if len(mines) != 4:
        raise ValueError("the student's replay counts a win at 21 open cells: 4 mines")
    MINES, OPENING = set(mines), opening
    history, status = play_order(order)
    opened, _ = initial()
    for cell in history:  # the same reveals again, to count what they opened
        if cell not in MINES:
            reveal(opened, cell)
    return [row * 5 + col for row, col in history], status, len(opened)
