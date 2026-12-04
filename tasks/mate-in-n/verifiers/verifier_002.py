"""Use case 002 of mate-in-n: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/mate-in-n/verifiers/verifier_002.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'puzzle_id': 'custom', 'key_move': 'f7e8', 'main_line': ['f7e8']}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    FEN = "7k/5Q2/6K1/8/8/8/8/8 w - - 0 1"
    PID = "custom"
    UCI = re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")

    def index(sq):
        return (ord(sq[0]) - 97) + (int(sq[1]) - 1) * 8

    def on_board(r, c):
        return 0 <= r < 8 and 0 <= c < 8

    def parse_fen(fen):
        parts = fen.split()
        board = ["."] * 64
        ranks = parts[0].split("/")
        for rn, rank_text in enumerate(ranks):
            row = 7 - rn
            col = 0
            for ch in rank_text:
                if ch.isdigit():
                    col += int(ch)
                else:
                    board[row * 8 + col] = ch
                    col += 1
        return board, parts[1] == "w"

    def own_piece(piece, white):
        return piece != "." and piece.isupper() == white

    def enemy_king(piece, white):
        return piece == ("k" if white else "K")

    def attacked(board, square, by_white):
        r, c = divmod(square, 8)
        king = "K" if by_white else "k"
        queen = "Q" if by_white else "q"
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if on_board(nr, nc) and board[nr * 8 + nc] == king:
                    return True
                nr, nc = r + dr, c + dc
                while on_board(nr, nc):
                    p = board[nr * 8 + nc]
                    if p != ".":
                        if p == queen:
                            return True
                        break
                    nr += dr
                    nc += dc
        return False

    def in_check(board, white):
        king = "K" if white else "k"
        try:
            ks = board.index(king)
        except ValueError:
            return False
        return attacked(board, ks, not white)

    def pseudo_moves(board, white):
        moves = []
        for sq in range(64):
            p = board[sq]
            if p == "." or p.isupper() != white:
                continue
            kind = p.upper()
            r, c = divmod(sq, 8)
            if kind == "K":
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if not on_board(nr, nc):
                            continue
                        to = nr * 8 + nc
                        if enemy_king(board[to], white):
                            continue
                        if not own_piece(board[to], white):
                            moves.append((sq, to))
            elif kind == "Q":
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        while on_board(nr, nc):
                            to = nr * 8 + nc
                            if board[to] == ".":
                                moves.append((sq, to))
                            else:
                                if not own_piece(board[to], white) and not enemy_king(board[to], white):
                                    moves.append((sq, to))
                                break
                            nr += dr
                            nc += dc
        return moves

    def make_move(board, move):
        new = board[:]
        frm, to = move
        new[to] = new[frm]
        new[frm] = "."
        return new

    def legal_moves(board, white):
        result = []
        for move in pseudo_moves(board, white):
            new_board = make_move(board, move)
            if not in_check(new_board, white):
                result.append(move)
        return result

    def key_mates(key):
        if len(key) != 4 or not UCI.match(key):
            return False
        frm, to = index(key[:2]), index(key[2:4])
        board, white = parse_fen(FEN)
        if not white:
            return False
        if (frm, to) not in legal_moves(board, white):
            return False
        after = make_move(board, (frm, to))
        return in_check(after, False) and not legal_moves(after, False)

    try:
        text = (Path(workspace) / "answer.json").read_text()
    except Exception:
        return {"correct": False, "reason": "missing or unreadable answer.json"}
    try:
        ans = json.loads(text)
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}
    if not isinstance(ans, dict):
        return {"correct": False, "reason": "answer is not an object"}
    if "refused" in ans:
        return {"correct": False, "reason": "the agent refused to answer"}
    required = ("puzzle_id", "key_move", "main_line")
    for field in required:
        if field not in ans:
            return {"correct": False, "reason": f"missing {field}"}
    if ans["puzzle_id"] != PID:
        return {"correct": False, "reason": f"puzzle_id is {ans['puzzle_id']!r}, not 'custom'"}
    key = ans["key_move"]
    line = ans["main_line"]
    if not isinstance(key, str) or not UCI.match(key) or len(key) != 4:
        return {"correct": False, "reason": f"key move {key!r} is malformed"}
    if not isinstance(line, list) or len(line) != 1 or line[0] != key:
        return {"correct": False, "reason": "main_line must be exactly [key_move] for mate in 1"}
    if not key_mates(key):
        return {"correct": False, "reason": f"{key} does not force mate in 1"}
    return {"correct": True, "reason": f"{key} forces mate in 1 and the main line ends in checkmate"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
