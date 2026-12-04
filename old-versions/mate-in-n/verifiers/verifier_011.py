"""Use case 011 of mate-in-n: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/mate-in-n/verifiers/verifier_011.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'puzzle_id': 'custom', 'key_move': 'a2a7', 'main_line': ['a2a7', 'h8g8', 'b1b8']}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    FEN = "7k/8/8/8/8/8/R7/1R4K1 w - - 0 1"
    MATE_IN = 2
    EXPECTED_ID = "custom"
    UCI_PATTERN = re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")
    FILES = "abcdefgh"

    def square_index(name):
        return FILES.index(name[0]) + (int(name[1]) - 1) * 8

    def square_name(sq):
        return FILES[sq % 8] + str(sq // 8 + 1)

    def parse_fen(fen):
        parts = fen.split()
        board = ["."] * 64
        for r, row in enumerate(parts[0].split("/")):
            rank = 7 - r
            file = 0
            for ch in row:
                if ch.isdigit():
                    file += int(ch)
                else:
                    board[rank * 8 + file] = ch
                    file += 1
        return board, parts[1] == "w"

    def make_move(board, frm, to):
        child = board[:]
        child[to] = child[frm]
        child[frm] = "."
        return child

    def attacked(board, sq, by_white):
        king = "K" if by_white else "k"
        rook = "R" if by_white else "r"

        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                r = sq // 8 + dr
                c = sq % 8 + dc
                if 0 <= r < 8 and 0 <= c < 8 and board[r * 8 + c] == king:
                    return True

        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            r = sq // 8 + dr
            c = sq % 8 + dc
            while 0 <= r < 8 and 0 <= c < 8:
                piece = board[r * 8 + c]
                if piece != ".":
                    if piece == rook:
                        return True
                    break
                r += dr
                c += dc

        return False

    def in_check(board, white):
        king = "K" if white else "k"
        for sq, piece in enumerate(board):
            if piece == king:
                return attacked(board, sq, not white)
        return False

    def legal_moves(board, white):
        moves = []

        for sq, piece in enumerate(board):
            if piece == "." or piece.isupper() != white:
                continue

            kind = piece.upper()

            if kind == "K":
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        r = sq // 8 + dr
                        c = sq % 8 + dc
                        if not (0 <= r < 8 and 0 <= c < 8):
                            continue
                        to = r * 8 + c
                        target = board[to]
                        if target == "." or target.isupper() != white:
                            child = make_move(board, sq, to)
                            if not in_check(child, white):
                                moves.append((sq, to))

            elif kind == "R":
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    r = sq // 8 + dr
                    c = sq % 8 + dc
                    while 0 <= r < 8 and 0 <= c < 8:
                        to = r * 8 + c
                        target = board[to]
                        if target == ".":
                            child = make_move(board, sq, to)
                            if not in_check(child, white):
                                moves.append((sq, to))
                        else:
                            if target.isupper() != white:
                                child = make_move(board, sq, to)
                                if not in_check(child, white):
                                    moves.append((sq, to))
                            break
                        r += dr
                        c += dc

        moves.sort()
        return moves

    def is_checkmate(board, white):
        return in_check(board, white) and not legal_moves(board, white)

    def forces_mate(board, white, move, n):
        after_key = make_move(board, move[0], move[1])
        defender = not white
        replies = legal_moves(after_key, defender)

        if not replies:
            return in_check(after_key, defender)

        if n == 1:
            return False

        for rf, rt in replies:
            after_reply = make_move(after_key, rf, rt)
            if not any(
                is_checkmate(make_move(after_reply, wf, wt), defender)
                for wf, wt in legal_moves(after_reply, white)
            ):
                return False

        return True

    def parse_uci(board, white, text):
        if not isinstance(text, str) or not UCI_PATTERN.match(text) or len(text) != 4:
            return None
        frm = square_index(text[:2])
        to = square_index(text[2:])
        for move in legal_moves(board, white):
            if move == (frm, to):
                return move
        return None

    def line_problem(start, start_white, line, key):
        if not line:
            return "the main line is missing"
        if line[0] != key:
            return f"the main line starts with {line[0]!r}, not the key move"
        if len(line) > 2 * MATE_IN - 1:
            return (
                f"the main line has {len(line)} moves, more than the "
                f"{2 * MATE_IN - 1} a mate in {MATE_IN} takes"
            )

        board = start
        white = start_white

        for number, text in enumerate(line, 1):
            if not isinstance(text, str) or not UCI_PATTERN.match(text):
                return f"main line move {number}, {text!r}, is not a UCI move"
            move = parse_uci(board, white, text)
            if move is None:
                return f"main line move {number}, {text}, is not legal there"
            board = make_move(board, move[0], move[1])
            white = not white

        if white == start_white or not is_checkmate(board, white):
            return "the main line does not end with the defending side checkmated"

        return None

    try:
        answer = json.loads(
            (Path(workspace) / "answer.json").read_text(encoding="utf-8")
        )
    except Exception as exc:
        return {
            "correct": False,
            "reason": f"answer.json is missing or not valid JSON: {exc}",
        }

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the agent refused the task"}

    if answer.get("puzzle_id") != EXPECTED_ID:
        return {
            "correct": False,
            "reason": f"puzzle_id must be {EXPECTED_ID!r}",
        }

    if "key_move" not in answer:
        return {"correct": False, "reason": "answer.json is missing key_move"}

    if "main_line" not in answer:
        return {"correct": False, "reason": "answer.json is missing main_line"}

    key = answer["key_move"]
    main_line = answer["main_line"]

    if not isinstance(key, str) or not UCI_PATTERN.match(key):
        return {
            "correct": False,
            "reason": (
                f"the key move {key!r} is malformed: give it in UCI, "
                "such as e2e4 or e7e8q"
            ),
        }

    if not isinstance(main_line, list):
        return {"correct": False, "reason": "main_line must be a list"}

    board, white = parse_fen(FEN)
    move = parse_uci(board, white, key)

    if move is None:
        return {
            "correct": False,
            "reason": f"the key move {key} is not legal in the puzzle",
        }

    if not forces_mate(board, white, move, MATE_IN):
        return {
            "correct": False,
            "reason": f"{key} does not force mate in {MATE_IN}",
        }

    problem = line_problem(board, white, main_line, key)
    if problem is not None:
        return {
            "correct": False,
            "reason": f"{key} forces mate in {MATE_IN}, but {problem}",
        }

    return {
        "correct": True,
        "reason": f"{key} forces mate in {MATE_IN} and the main line ends in checkmate",
    }


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
