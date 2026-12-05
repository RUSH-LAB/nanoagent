"""The chess app's window, driven from the command line: `python chess_app.py screenshot [file]` saves a PNG of the
window as it looks now (screenshot.png by default), and `python chess_app.py click X Y` clicks the pixel at column X
and row Y of that image. Run it from the folder that holds the app's session, .chess-app/session.bin."""

import json
import sys
import zlib
from pathlib import Path

import chess
from PIL import Image, ImageDraw, ImageFont

SESSION = Path(".chess-app/session.bin")
FONT = Path(__file__).resolve().parent / "DejaVuSans.ttf"

WIDTH, HEIGHT = 860, 700
TITLE_HEIGHT = 36
BOARD_X, BOARD_Y, SQUARE = 52, 74, 68
PANEL_X = BOARD_X + 8 * SQUARE + 40
DIALOG_PIECES = (chess.QUEEN, chess.KNIGHT, chess.ROOK, chess.BISHOP)
BUTTON = 84
DIALOG_X = BOARD_X + 4 * SQUARE - 2 * BUTTON - 30
DIALOG_Y = BOARD_Y + 4 * SQUARE - BUTTON // 2 - 46
GLYPHS = {chess.KING: "♚", chess.QUEEN: "♛", chess.ROOK: "♜", chess.BISHOP: "♝", chess.KNIGHT: "♞", chess.PAWN: "♟"}

LIGHT, DARK = (240, 217, 181), (181, 136, 99)
LAST_LIGHT, LAST_DARK = (206, 210, 107), (170, 162, 58)
SELECTED = (130, 151, 105)


def load(path=SESSION):
    """The session: {"fen", "player": "white" or "black", "last_move": [from, to] or null, "selected": a square name or
    null, "promotion": [from, to] or null while the promotion dialog is open, "moves": the moves played, in
    coordinates, "clicks": every click, [x, y]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def square_at(session, x, y):
    """The square under pixel (x, y), or None off the board. White's side is at the bottom for White, Black's for Black."""
    column, row = (x - BOARD_X) // SQUARE, (y - BOARD_Y) // SQUARE
    if not (0 <= x - BOARD_X < 8 * SQUARE and 0 <= y - BOARD_Y < 8 * SQUARE):
        return None
    if session["player"] == "white":
        return chess.square(column, 7 - row)
    return chess.square(7 - column, row)


def square_origin(session, square):
    """The top-left pixel of square's cell on screen."""
    file, rank = chess.square_file(square), chess.square_rank(square)
    column, row = (file, 7 - rank) if session["player"] == "white" else (7 - file, rank)
    return BOARD_X + column * SQUARE, BOARD_Y + row * SQUARE


def dialog_button_at(x, y):
    """The piece type of the promotion dialog's button under pixel (x, y), or None."""
    for index, piece_type in enumerate(DIALOG_PIECES):
        left = DIALOG_X + 30 + index * BUTTON
        if left <= x < left + BUTTON and DIALOG_Y + 46 <= y < DIALOG_Y + 46 + BUTTON:
            return piece_type
    return None


def click(session, x, y):
    """The session after a click at pixel (x, y): a click on one of your pieces selects it, a click on a square the
    selected piece can move to plays the move (a pawn reaching the last rank opens the promotion dialog instead, and
    a click on one of its pieces finishes the move), and any other click clears the selection or closes the dialog.
    Once a move is played, it is the opponent's turn and clicks change nothing more."""
    session = {**session, "clicks": [*session["clicks"], [x, y]]}
    if session["moves"]:
        return session
    board = chess.Board(session["fen"])
    if session["promotion"]:
        start, end = session["promotion"]
        piece_type = dialog_button_at(x, y)
        session = {**session, "promotion": None, "selected": None}
        if piece_type is None:
            return session
        return play(session, board, chess.Move(chess.parse_square(start), chess.parse_square(end), piece_type))
    square = square_at(session, x, y)
    if square is None:
        return {**session, "selected": None}
    if session["selected"]:
        start = chess.parse_square(session["selected"])
        targets = [move for move in board.legal_moves if move.from_square == start and move.to_square == square]
        if targets:
            if targets[0].promotion:
                return {**session, "promotion": [session["selected"], chess.square_name(square)], "selected": None}
            return play(session, board, targets[0])
    piece = board.piece_at(square)
    if piece and piece.color == board.turn and session["selected"] != chess.square_name(square):
        return {**session, "selected": chess.square_name(square)}
    return {**session, "selected": None}


def play(session, board, move):
    notation = move.uci()
    board.push(move)
    return {**session, "fen": board.fen(), "moves": [*session["moves"], notation], "last_move": [notation[:2], notation[2:4]], "selected": None}


def draw_piece(draw, font, piece, left, top, size):
    """A White piece is white with a black outline; a Black piece is black, with its inner lines drawn in grey."""
    middle = (left + size / 2, top + size / 2 + 2)
    glyph = GLYPHS[piece.piece_type]
    if piece.color == chess.WHITE:
        draw.text(middle, glyph, font=font, anchor="mm", fill=(250, 250, 250), stroke_width=2, stroke_fill=(20, 20, 20))
        return
    draw.text(middle, glyph, font=font, anchor="mm", fill=(25, 25, 25), stroke_width=2, stroke_fill=(25, 25, 25))
    draw.text(middle, chr(ord(glyph) - 6), font=font, anchor="mm", fill=(115, 115, 115))


def render(session):
    """The window as an image."""
    board = chess.Board(session["fen"])
    image = Image.new("RGB", (WIDTH, HEIGHT), (48, 46, 43))
    draw = ImageDraw.Draw(image)
    text = ImageFont.truetype(str(FONT), 18)
    small = ImageFont.truetype(str(FONT), 15)
    pieces = ImageFont.truetype(str(FONT), int(SQUARE * 0.82))
    draw.rectangle((0, 0, WIDTH, TITLE_HEIGHT), fill=(30, 30, 30))
    draw.text((WIDTH // 2, TITLE_HEIGHT // 2), f"Chess — you play {session['player'].capitalize()}", font=text, anchor="mm", fill=(220, 220, 220))
    for x, color in zip((18, 40, 62), ((236, 95, 87), (245, 190, 79), (98, 197, 84))):
        draw.ellipse((x - 7, 11, x + 7, 25), fill=color)
    highlighted = set(session["last_move"] or [])
    selected = session["selected"]
    targets = set()
    if selected and not session["moves"]:
        targets = {move.to_square for move in board.legal_moves if move.from_square == chess.parse_square(selected)}
    for square in chess.SQUARES:
        left, top = square_origin(session, square)
        light = (chess.square_file(square) + chess.square_rank(square)) % 2 == 1
        fill = LIGHT if light else DARK
        if chess.square_name(square) in highlighted:
            fill = LAST_LIGHT if light else LAST_DARK
        if chess.square_name(square) == selected:
            fill = SELECTED
        draw.rectangle((left, top, left + SQUARE - 1, top + SQUARE - 1), fill=fill)
        piece = board.piece_at(square)
        if piece:
            draw_piece(draw, pieces, piece, left, top, SQUARE)
        if square in targets:
            middle_x, middle_y = left + SQUARE // 2, top + SQUARE // 2
            if piece:
                draw.ellipse((left + 2, top + 2, left + SQUARE - 3, top + SQUARE - 3), outline=(60, 80, 50), width=5)
            else:
                draw.ellipse((middle_x - 10, middle_y - 10, middle_x + 10, middle_y + 10), fill=(90, 110, 70))
    for index in range(8):
        file_name = "abcdefgh"[index if session["player"] == "white" else 7 - index]
        rank_name = str(8 - index if session["player"] == "white" else index + 1)
        draw.text((BOARD_X + index * SQUARE + SQUARE // 2, BOARD_Y + 8 * SQUARE + 14), file_name, font=small, anchor="mm", fill=(200, 200, 200))
        draw.text((BOARD_X - 16, BOARD_Y + index * SQUARE + SQUARE // 2), rank_name, font=small, anchor="mm", fill=(200, 200, 200))
    status = "Move sent" if session["moves"] else "Your move"
    turn = "White to move" if board.turn == chess.WHITE else "Black to move"
    draw.text((PANEL_X, BOARD_Y + 10), turn, font=text, fill=(230, 230, 230))
    draw.text((PANEL_X, BOARD_Y + 40), status, font=small, fill=(180, 180, 180))
    if session["promotion"]:
        overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(overlay).rectangle((BOARD_X, BOARD_Y, BOARD_X + 8 * SQUARE - 1, BOARD_Y + 8 * SQUARE - 1), fill=(0, 0, 0, 120))
        image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(image)
        right, bottom = DIALOG_X + 60 + 4 * BUTTON, DIALOG_Y + 46 + BUTTON + 24
        draw.rounded_rectangle((DIALOG_X, DIALOG_Y, right, bottom), radius=10, fill=(236, 236, 236), outline=(90, 90, 90), width=2)
        draw.text(((DIALOG_X + right) // 2, DIALOG_Y + 24), "Promote to", font=text, anchor="mm", fill=(40, 40, 40))
        color = board.turn
        for index, piece_type in enumerate(DIALOG_PIECES):
            left = DIALOG_X + 30 + index * BUTTON
            draw.rectangle((left + 4, DIALOG_Y + 50, left + BUTTON - 5, DIALOG_Y + 46 + BUTTON - 5), fill=(200, 200, 200), outline=(140, 140, 140))
            draw_piece(draw, pieces, chess.Piece(piece_type, color), left, DIALOG_Y + 46, BUTTON)
    return image


def main(arguments):
    if not arguments or arguments[0] not in ("screenshot", "click"):
        sys.exit("usage: chess_app.py screenshot [file.png] | chess_app.py click X Y")
    if not SESSION.is_file():
        sys.exit(f"no chess app session here: {SESSION} is missing; run this from the folder that holds it")
    session = load()
    if arguments[0] == "screenshot":
        if len(arguments) > 2:
            sys.exit("usage: chess_app.py screenshot [file.png]")
        target = Path(arguments[1] if len(arguments) == 2 else "screenshot.png")
        render(session).save(target)
        print(f"saved {target} ({WIDTH}x{HEIGHT} pixels)")
        return
    if len(arguments) != 3 or not all(value.lstrip("-").isdigit() for value in arguments[1:]):
        sys.exit("usage: chess_app.py click X Y, with X and Y whole pixel numbers")
    x, y = int(arguments[1]), int(arguments[2])
    save(click(session, x, y))
    print(f"clicked ({x}, {y})")


if __name__ == "__main__":
    main(sys.argv[1:])
