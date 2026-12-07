---
name: chess-app
description: Read the board from a chess app's screenshot, choose the move by fixed rules, and play it by clicking the app's pixels.
---

# Play a move in the chess app

Someone has a chess game open in their chess app and it is their turn. You look at the app's window, work out the position, choose the move by the rules below and play it by clicking, as they would with the mouse. You get one move: once it is played, it is the opponent's turn and the app takes no more moves.

## The app

You cannot see the screen directly; the app is driven by the program `tools/chess_app.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python`, from the folder that holds the app's session (the `.chess-app` folder; that is the person's folder, your workspace):

- `python <skill folder>/tools/chess_app.py screenshot` saves a PNG of the window as it looks now, `screenshot.png` (or the file you name after `screenshot`). Open the image to look at it.
- `python <skill folder>/tools/chess_app.py click X Y` clicks the pixel at column X and row Y of that image, counted in pixels from its top-left corner (X to the right, Y down). It prints only where it clicked; take a new screenshot to see what the click did.

Never open, read, copy or edit anything in `.chess-app` yourself: it is the app's own data, and the result is judged from the app's record of your clicks. A session changed other than by clicking counts as no move.

## Reading the window

- The title bar says which side you play. Your side's pieces sit at the bottom of the board: for White, rank 1 is at the bottom and the a-file on the left; **for Black the board is turned around**, rank 1 at the top and the h-file on the left. The letters under the board and the numbers to its left name the files and ranks as shown.
- White pieces are white with a black outline; Black pieces are solid black. Tell the six kinds apart carefully: a pawn is a round head on a wide base with no mark; a bishop is slimmer and taller, with a small ball on its head and a cross cut into it; a king has a broad rounded crown with a small cross standing on top; a queen has a crown of five points, each tipped with a ball. Crop and enlarge the screenshot (Pillow is installed) to look at each square rather than guessing from the whole image.
- The two squares of the opponent's last move, where it came from and where it went, are tinted yellow-green.
- A click on one of your pieces selects it: its square turns green, and every square it can legally move to is marked, an empty one with a dot and an occupied one with a ring. The panel on the right says whose move it is.

Write down the full position (every piece and its square) before choosing a move, and check it against the screenshot square by square.

## The position's rules

- It is your move, as the title bar says.
- **Castling**: a king and a rook both standing on their starting squares (the king on e1 or e8, the rook on a1, h1, a8 or h8 of its own color) have never moved, and that castling is allowed by the usual rules (no pieces between them, the king not in check, not passing through or landing on an attacked square). A king or rook anywhere else has moved.
- **En passant**: allowed only when the highlighted last move is an enemy pawn advancing two squares; a pawn of yours beside it may then capture it en passant.
- Promotion may be to a queen, rook, bishop or knight.

## Choosing the move

Consider every legal move you have, including castling, en passant and each of the four promotions.

Piece values: pawn 1, knight 3, bishop 3, rook 5, queen 9 (the king has none).

1. **Checkmate**: if a move checkmates the opponent, play it.
2. Otherwise, a move is **ruled out** if, after it, the opponent has no legal move and is not in check (stalemate), or the opponent has a move that checkmates you.
3. The **gain** of a move is the value of the piece it captures (en passant captures a pawn, 1), plus, for a promotion, the new piece's value minus 1; then, if after the move the opponent has any legal move that captures the piece you just moved on its new square, subtract that piece's value (for a promotion, the new piece's). Quiet moves and castling capture nothing.
4. Among the moves not ruled out, play the one with the largest gain, if that gain is more than 0.
5. If no move checkmates and no move that is not ruled out has a gain above 0, play no move.

Each position you are shown has at most one move chosen this way; finding two means the position was misread.

## Playing the move

Click the centre of the moving piece's square, take a screenshot to check that it is selected and that the target square is marked, then click the centre of the target square.

- **Castling**: click the king, then the square two squares toward the rook (g1, c1, g8 or c8). Clicking the rook does not castle.
- **En passant**: click your pawn, then the empty square the enemy pawn passed over.
- **Promotion**: click the pawn, then the square on the last rank; a "Promote to" dialog opens over the board with four buttons showing, from left to right, a queen, a knight, a rook and a bishop. Click the button of the piece you chose. A click anywhere else closes the dialog without moving, and the pawn must be clicked again.

A click on another of your pieces selects that one instead, and a click on a square the selected piece cannot reach clears the selection, so a misplaced click before the move is harmless. Once the move is played, take a screenshot to confirm it: the panel says the move was sent.

## Output format

The move itself is played in the app, by clicks only: afterwards the app's record holds exactly the move you chose, and nothing in `.chess-app` has changed in any other way. When the rules choose no move, the app is left as it was.

In the reply, say what position you read and why the move is the one the rules choose. End the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line: `Move: ` and the move you played in coordinates, the from-square then the to-square in lowercase, a promotion adding the new piece's lowercase letter (`q`, `r`, `b` or `n`), castling written as the king's move:

```
<answer>
Move: e7e8n
</answer>
```

If the rules choose no move, play nothing and the line is `Move: none`.
