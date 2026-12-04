"""Use case 001 of chess-forced-mate: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/chess-forced-mate/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer': 'White can force checkmate within 2 move(s). Play Qd7 (e6d7). Example: Qd7 Kg8 Qg7#. The line '
           'audit confirms every move is legal and the final move is checkmate. The strategy certificate '
           'covers every legal defense. Puzzle rules exclude repetition and move-count draws.',
 'request': {'fen': '7k/8/4QK2/8/8/8/8/8 w - - 0 1', 'max_moves': 2},
 'status': 'forced_mate',
 'first_move': 'e6d7',
 'line': [{'move': 'e6d7', 'fen': '7k/3Q4/5K2/8/8/8/8/8 b - - 1 1', 'in_check': False, 'checkmate': False},
          {'move': 'h8g8', 'fen': '6k1/3Q4/5K2/8/8/8/8/8 w - - 2 2', 'in_check': False, 'checkmate': False},
          {'move': 'd7g7', 'fen': '6k1/6Q1/5K2/8/8/8/8/8 b - - 3 2', 'in_check': True, 'checkmate': True}],
 'line_audit': {'request': {'fen': '7k/8/4QK2/8/8/8/8/8 w - - 0 1', 'moves': ['e6d7', 'h8g8', 'd7g7']},
                'legal': True,
                'first_illegal_index': None,
                'steps': [{'move': 'e6d7',
                           'fen': '7k/3Q4/5K2/8/8/8/8/8 b - - 1 1',
                           'in_check': False,
                           'checkmate': False},
                          {'move': 'h8g8',
                           'fen': '6k1/3Q4/5K2/8/8/8/8/8 w - - 2 2',
                           'in_check': False,
                           'checkmate': False},
                          {'move': 'd7g7',
                           'fen': '6k1/6Q1/5K2/8/8/8/8/8 b - - 3 2',
                           'in_check': True,
                           'checkmate': True}],
                'final_fen': '6k1/6Q1/5K2/8/8/8/8/8 b - - 3 2',
                'ends_in_checkmate': True,
                'winner': 'white',
                'is_mating_line': True},
 'proof': [{'winning': True, 'reason': 'branch', 'children': [{'move': 'e6d7', 'child': 1}]},
           {'winning': True, 'reason': 'branch', 'children': [{'move': 'h8g8', 'child': 2}]},
           {'winning': True, 'reason': 'branch', 'children': [{'move': 'd7g7', 'child': 3}]},
           {'winning': True, 'reason': 'checkmate', 'children': []}]}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from dataclasses import dataclass
    from pathlib import Path

    @dataclass
    class Position:
        board: tuple
        turn: str
        rights: str
        ep: object
        half: int
        full: int

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def side(piece):
        return "w" if piece.isupper() else "b"

    def other(color):
        return "b" if color == "w" else "w"

    def square(name_):
        return ord(name_[0]) - ord("a") + 8 * (int(name_[1]) - 1)

    def name(index):
        return "abcdefgh"[index % 8] + str(1 + index // 8)

    def attackers(position, target, color):
        found = []
        tx, ty = target % 8, target // 8
        for index, piece in enumerate(position.board):
            if piece == "." or side(piece) != color:
                continue
            x, y = index % 8, index // 8
            dx, dy = tx - x, ty - y
            kind = piece.lower()
            if kind == "p":
                hits = abs(dx) == 1 and dy == (1 if color == "w" else -1)
            elif kind == "n":
                hits = (abs(dx), abs(dy)) in ((1, 2), (2, 1))
            elif kind == "k":
                hits = max(abs(dx), abs(dy)) == 1
            else:
                diagonal = abs(dx) == abs(dy) and dx != 0
                straight = (dx == 0) != (dy == 0)
                hits = (kind in "bq" and diagonal) or (kind in "rq" and straight)
                if hits:
                    sx = (dx > 0) - (dx < 0)
                    sy = (dy > 0) - (dy < 0)
                    hits = all(
                        position.board[x + sx * i + 8 * (y + sy * i)] == "."
                        for i in range(1, max(abs(dx), abs(dy)))
                    )
            if hits:
                found.append(index)
        return found

    def checked(position, color=None):
        color = position.turn if color is None else color
        king = "K" if color == "w" else "k"
        return bool(attackers(position, position.board.index(king), other(color)))

    def parse(fen):
        require(isinstance(fen, str) and len(fen) <= 200, "FEN must be at most 200 characters")
        fields = fen.split()
        require(len(fields) == 6, "supply all six standard FEN fields")
        placement, turn, rights, ep, half, full = fields
        ranks = placement.split("/")
        require(len(ranks) == 8, "FEN needs eight ranks")
        board = ["."] * 64
        for y, rank in zip(range(7, -1, -1), ranks):
            x, digit = 0, False
            for token in rank:
                if token in "12345678":
                    require(not digit, "adjacent FEN empty-square counts are invalid")
                    x += int(token)
                    digit = True
                else:
                    require(token in "PNBRQKpnbrqk" and x < 8, "invalid FEN piece or rank")
                    board[x + 8 * y] = token
                    x += 1
                    digit = False
            require(x == 8, "each FEN rank must contain eight squares")
        require(turn in ("w", "b"), "FEN turn must be w or b")
        require(rights == "-" or bool(re.fullmatch(r"K?Q?k?q?", rights)), "use ordered standard KQkq castling flags")
        require(ep == "-" or bool(re.fullmatch(r"[a-h][36]", ep)), "invalid en-passant square")
        require(
            bool(re.fullmatch(r"[0-9]{1,7}", half)) and bool(re.fullmatch(r"[0-9]{1,7}", full)),
            "invalid move counters",
        )
        require(0 <= int(half) <= 1000000 and 1 <= int(full) <= 1000000, "FEN move counters outside supported bounds")
        require(board.count("K") == board.count("k") == 1, "exactly one king per side is required")
        for color, pawn in (("w", "P"), ("b", "p")):
            require(
                sum(p != "." and side(p) == color for p in board) <= 16 and board.count(pawn) <= 8,
                "too many pieces or pawns",
            )
        require(all(p.lower() != "p" for p in board[:8] + board[56:]), "pawns cannot occupy the first or eighth rank")
        castling = {"K": (4, "K", 7, "R"), "Q": (4, "K", 0, "R"), "k": (60, "k", 63, "r"), "q": (60, "k", 56, "r")}
        for flag in rights.replace("-", ""):
            king_sq, king, rook_sq, rook = castling[flag]
            require(
                board[king_sq] == king and board[rook_sq] == rook,
                "castling rights require the original king/rook squares",
            )
        target = None if ep == "-" else square(ep)
        if target is not None:
            step = 8 if turn == "w" else -8
            require(target // 8 == (5 if turn == "w" else 2), "en-passant rank contradicts side to move")
            require(
                board[target] == board[target + step] == "." and board[target - step] == ("p" if turn == "w" else "P"),
                "en-passant field requires the preceding double pawn push",
            )
            require(int(half) == 0, "a preceding double pawn push resets the halfmove clock")
        result = Position(tuple(board), turn, rights.replace("-", ""), target, int(half), int(full))
        require(not checked(result, other(turn)), "the side that just moved cannot have left its own king in check")
        require(
            len(attackers(result, board.index("K" if turn == "w" else "k"), other(turn))) <= 2,
            "more than two simultaneous checkers is not a legal starting position",
        )
        return result

    def fen(position):
        ranks = []
        for y in range(7, -1, -1):
            row, empty = "", 0
            for piece in position.board[8 * y : 8 * y + 8]:
                if piece == ".":
                    empty += 1
                else:
                    row += (str(empty) if empty else "") + piece
                    empty = 0
            ranks.append(row + (str(empty) if empty else ""))
        return " ".join(
            (
                "/".join(ranks),
                position.turn,
                position.rights or "-",
                "-" if position.ep is None else name(position.ep),
                str(position.half),
                str(position.full),
            )
        )

    def push(position, move):
        start, end = square(move[:2]), square(move[2:4])
        board = list(position.board)
        piece, captured = board[start], board[end]
        if piece.lower() == "p" and end == position.ep and captured == "." and start % 8 != end % 8:
            board[end - (8 if position.turn == "w" else -8)] = "."
            captured = "p" if position.turn == "w" else "P"
        board[start], board[end] = ".", piece
        if len(move) == 5:
            board[end] = move[4].upper() if position.turn == "w" else move[4]
        if piece.lower() == "k" and abs(end - start) == 2:
            rook_from, rook_to = (start + 3, start + 1) if end > start else (start - 4, start - 1)
            board[rook_to], board[rook_from] = board[rook_from], "."
        rights = position.rights
        if piece == "K":
            rights = rights.replace("K", "").replace("Q", "")
        if piece == "k":
            rights = rights.replace("k", "").replace("q", "")
        for corner, flag in ((0, "Q"), (7, "K"), (56, "q"), (63, "k")):
            if start == corner or end == corner:
                rights = rights.replace(flag, "")
        ep = (start + end) // 2 if piece.lower() == "p" and abs(end - start) == 16 else None
        half = 0 if piece.lower() == "p" or captured != "." else position.half + 1
        return Position(tuple(board), other(position.turn), rights, ep, half, position.full + (position.turn == "b"))

    def candidates(position):
        board, color = position.board, position.turn
        for start, piece in enumerate(board):
            if piece == "." or side(piece) != color:
                continue
            kind, x, y = piece.lower(), start % 8, start // 8

            def emit(end, start=start, kind=kind):
                prefix = name(start) + name(end)
                return [prefix + p for p in "qrbn"] if kind == "p" and end // 8 in (0, 7) else [prefix]

            if kind == "p":
                direction = 1 if color == "w" else -1
                end = start + 8 * direction
                if 0 <= end < 64 and board[end] == ".":
                    yield from emit(end)
                    if y == (1 if color == "w" else 6) and board[end + 8 * direction] == ".":
                        yield from emit(end + 8 * direction)
                for dx in (-1, 1):
                    tx, ty = x + dx, y + direction
                    if 0 <= tx < 8 and 0 <= ty < 8:
                        end = tx + 8 * ty
                        target = board[end]
                        if (target != "." and side(target) != color and target.lower() != "k") or end == position.ep:
                            yield from emit(end)
                continue
            if kind in "nk":
                vectors = (
                    [(a, b) for a in range(-2, 3) for b in range(-2, 3) if (abs(a), abs(b)) in ((1, 2), (2, 1))]
                    if kind == "n"
                    else [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
                )
            else:
                vectors = []
                if kind in "bq":
                    vectors += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
                if kind in "rq":
                    vectors += [(1, 0), (-1, 0), (0, 1), (0, -1)]
            for dx, dy in vectors:
                tx, ty = x + dx, y + dy
                while 0 <= tx < 8 and 0 <= ty < 8:
                    end = tx + 8 * ty
                    target = board[end]
                    if target == "." or (side(target) != color and target.lower() != "k"):
                        yield from emit(end)
                    if target != "." or kind in "nk":
                        break
                    tx, ty = tx + dx, ty + dy
            if kind == "k" and start == (4 if color == "w" else 60) and not checked(position):
                for flag, delta, rook_sq in (
                    ("K" if color == "w" else "k", 2, start + 3),
                    ("Q" if color == "w" else "q", -2, start - 4),
                ):
                    stride = 1 if delta > 0 else -1
                    clear = range(start + stride, rook_sq, stride)
                    if (
                        flag in position.rights
                        and all(board[i] == "." for i in clear)
                        and all(not attackers(position, i, other(color)) for i in (start + stride, start + delta))
                    ):
                        yield name(start) + name(start + delta)

    def legal_moves(position):
        result = {}
        for move in sorted(candidates(position)):
            following = push(position, move)
            if not checked(following, position.turn):
                result[move] = following
        return result

    def insufficient(position):
        material = [(sq, p.lower()) for sq, p in enumerate(position.board) if p != "." and p.lower() != "k"]
        if any(p in "pqr" for _, p in material):
            return False
        if len(material) <= 1:
            return True
        return all(p == "b" for _, p in material) and len({(sq % 8 + sq // 8) % 2 for sq, _ in material}) == 1

    def notation(position, move, legal):
        require(move in legal, "notation requires a legal move")
        start, end = square(move[:2]), square(move[2:4])
        piece = position.board[start].upper()
        capture = position.board[end] != "." or (piece == "P" and start % 8 != end % 8)
        if piece == "K" and abs(end - start) == 2:
            text = "O-O" if end > start else "O-O-O"
        else:
            text = "" if piece == "P" else piece
            if piece == "P" and capture:
                text += move[0]
            elif piece != "P":
                rivals = [
                    square(candidate[:2])
                    for candidate in legal
                    if candidate[:2] != move[:2]
                    and candidate[2:4] == move[2:4]
                    and position.board[square(candidate[:2])].upper() == piece
                ]
                if rivals:
                    if all(other_sq % 8 != start % 8 for other_sq in rivals):
                        text += move[0]
                    elif all(other_sq // 8 != start // 8 for other_sq in rivals):
                        text += move[1]
                    else:
                        text += move[:2]
            text += ("x" if capture else "") + move[2:4]
            if len(move) == 5:
                text += "=" + move[4].upper()
        following = legal[move]
        if checked(following):
            text += "+" if legal_moves(following) else "#"
        return text

    given = {
        "fen": "7k/8/4QK2/8/8/8/8/8 w - - 0 1",
        "max_moves": 2,
    }

    def verify(given, made):
        initial = parse(given["fen"])
        attacker = initial.turn

        if made.get("request") != given:
            raise ValueError("returned request differs from the supplied puzzle")

        proof = made.get("proof")
        if not isinstance(proof, list) or not (0 < len(proof) <= 4096):
            raise ValueError("proof must contain 1 to 4096 nodes")
        if sum(len(node.get("children", [])) for node in proof) != len(proof) - 1:
            raise ValueError("certificate must be one bounded tree, with exactly one edge per non-root node")

        seen = set()
        depth = 2 * given["max_moves"] - 1

        def replay(index, position, remaining):
            if not isinstance(index, int) or not (0 <= index < len(proof)) or index in seen:
                raise ValueError("proof has an unknown, shared, or cyclic node")
            seen.add(index)
            node = proof[index]
            if not isinstance(node, dict):
                raise ValueError("proof node must be an object")

            legal = legal_moves(position)
            if not legal:
                expected_reason = "checkmate" if checked(position) else "stalemate"
                expected_win = expected_reason == "checkmate" and position.turn != attacker
            elif insufficient(position):
                expected_reason, expected_win = "insufficient_material", False
            elif remaining == 0:
                expected_reason, expected_win = "horizon", False
            else:
                if node.get("reason") != "branch":
                    raise ValueError("nonterminal node needs a branching proof")
                children = node.get("children")
                if not isinstance(children, list):
                    raise ValueError("branch children must be a list")
                moves = []
                for edge in children:
                    if not isinstance(edge, dict):
                        raise ValueError("bad proof edge")
                    moves.append(edge.get("move"))
                if len(set(moves)) != len(moves):
                    raise ValueError("proof contains duplicate or illegal moves")
                if any(move not in legal for move in moves):
                    raise ValueError("proof contains duplicate or illegal moves")

                existential = node.get("winning") == (position.turn == attacker)
                if existential:
                    if len(moves) != 1:
                        raise ValueError("proof omits a required legal move or supplies the wrong number of choices")
                else:
                    if set(moves) != set(legal):
                        raise ValueError("proof omits a required legal move or supplies the wrong number of choices")

                for edge in children:
                    child = edge.get("child")
                    if not isinstance(child, int) or child <= index:
                        raise ValueError("child indices must point forward")
                    child_win = replay(child, legal[edge["move"]], remaining - 1)
                    if child_win != node.get("winning"):
                        raise ValueError("branch does not support its parent's claimed outcome")
                return node.get("winning")

            if (
                node.get("reason") != expected_reason
                or node.get("winning") != expected_win
                or node.get("children") != []
            ):
                raise ValueError("leaf is not the claimed mate, stalemate, material draw, or exhausted horizon")
            return expected_win

        winning = replay(0, initial, depth)
        if len(seen) != len(proof):
            raise ValueError("proof includes unreachable extra nodes")

        expected_status = "forced_mate" if winning else "no_forced_mate_within_bound"
        if made.get("status") != expected_status:
            raise ValueError("wrong mate outcome")

        actor = "White" if initial.turn == "w" else "Black"

        if winning:
            if not isinstance(proof[0], dict) or not proof[0].get("children"):
                raise ValueError("winning strategy must start with a branch")
            if made.get("first_move") != proof[0]["children"][0]["move"]:
                raise ValueError("first move differs from the winning strategy")

            line = []
            labels = []
            index = 0
            position = initial
            while isinstance(proof[index], dict) and proof[index].get("children"):
                edge = proof[index]["children"][0]
                legal = legal_moves(position)
                labels.append(notation(position, edge["move"], legal))
                position = legal[edge["move"]]
                next_legal = legal_moves(position)
                line.append(
                    {
                        "move": edge["move"],
                        "fen": fen(position),
                        "in_check": checked(position),
                        "checkmate": checked(position) and not next_legal,
                    }
                )
                index = edge["child"]

            if not line or not line[-1]["checkmate"]:
                raise ValueError("illustrative line is not the certified legal mate line")
            if made.get("line") != line:
                raise ValueError("illustrative line is not the certified legal mate line")
            if made.get("line_audit") is None:
                raise ValueError("winning result is missing its automatic line audit")

            audit_moves = [item["move"] for item in line]
            audit_position = parse(given["fen"])
            audit_steps = []
            illegal = None
            for i, move in enumerate(audit_moves):
                current_legal = legal_moves(audit_position)
                if insufficient(audit_position) or move not in current_legal:
                    illegal = i
                    break
                audit_position = current_legal[move]
                following_legal = legal_moves(audit_position)
                audit_steps.append(
                    {
                        "move": move,
                        "fen": fen(audit_position),
                        "in_check": checked(audit_position),
                        "checkmate": checked(audit_position) and not following_legal,
                    }
                )

            all_legal = illegal is None
            mate = all_legal and checked(audit_position) and not legal_moves(audit_position)
            winner = ("black" if audit_position.turn == "w" else "white") if mate else None
            expected_audit = {
                "request": {"fen": given["fen"], "moves": audit_moves},
                "legal": all_legal,
                "first_illegal_index": illegal,
                "steps": audit_steps,
                "final_fen": fen(audit_position),
                "ends_in_checkmate": mate,
                "winner": winner,
                "is_mating_line": bool(mate and audit_moves and audit_position.turn != attacker),
            }
            if made.get("line_audit") != expected_audit:
                raise ValueError("line audit differs from the independently verified result")

            answer = (
                f"{actor} can force checkmate within {given['max_moves']} move(s). "
                f"Play {labels[0]} ({line[0]['move']}). Example: {' '.join(labels)}. "
                "The line audit confirms every move is legal and the final move is checkmate. "
                "The strategy certificate covers every legal defense. "
                "Puzzle rules exclude repetition and move-count draws."
            )
        else:
            if made.get("first_move") is not None or made.get("line"):
                raise ValueError("a negative result cannot advertise a winning move or mate line")
            if made.get("line_audit") is not None:
                raise ValueError("negative result cannot include a winning line audit")
            answer = (
                f"{actor} has no forced mate within {given['max_moves']} move(s). Longer wins may still exist. "
                "Puzzle rules exclude repetition and move-count draws."
            )

        if made.get("answer") != answer:
            raise ValueError("ready answer or algebraic notation differs from the verified result")

    try:
        path = Path(workspace) / "answer.json"
        try:
            text = path.read_text()
        except OSError:
            return {"correct": False, "reason": "missing answer.json"}

        try:
            made = json.loads(text)
        except ValueError:
            return {"correct": False, "reason": "answer.json is not valid JSON"}

        if not isinstance(made, dict):
            return {"correct": False, "reason": "answer.json must be a JSON object"}
        if "refused" in made:
            return {"correct": False, "reason": "refused"}

        verify(given, made)
        return {"correct": True, "reason": "valid"}

    except (ValueError, KeyError, IndexError, TypeError) as error:
        return {"correct": False, "reason": str(error)}
    except Exception as error:
        return {"correct": False, "reason": f"error: {error}"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
