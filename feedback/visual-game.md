<!-- markdownlint-disable MD024 -->

# Visual and game tasks

Games, puzzles and picture tasks, kept apart from the other drops. Their decisions are unchanged: most were dropped as testing a game or a model's vision more than an everyday need, and a few (av-sudoku-solver, kept; chess-app-move and chess-forced-mate, being revised) were moved here as games.

## [ ] av-sudoku-solver

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, sudoku, puzzles

Difficulty: Medium
  - Reason: The solving is one short program, but the agent has to read the digits from a screenshot, keeping only the printed givens and ignoring the player's own entries and notes; one misread digit gives a different puzzle, and some puzzles have no solution

Skill summary: Given a screenshot or photo of a sudoku, it reads the digits the puzzle started with, ignoring anything the player filled in, and fills in the rest of the grid, or says the puzzle can't be solved

Background (non-technical general description): Sudoku is a number puzzle on a 9 by 9 grid. Some digits are printed at the start, and you fill in the empty cells so that every row, every column and every 3 by 3 box holds 1 to 9 exactly once. In a sudoku app, the player's own guesses and small pencil notes appear on the same grid as the printed digits, usually in a different colour, and the guesses may be wrong. Some puzzles have no solution at all, for example when a digit was copied wrong

### [ ] Task prompt

- Example: I've been staring at this one for ages and I'm stuck. Can you finish it for me?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who plays sudoku in an app can use it, and it can work together with other puzzle or image reading skills
- Unique and specific to the task prompt: No
  - Reason: It works for any 9x9 sudoku screenshot, not just this prompt
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It says which digits in a screenshot are the puzzle's givens: the player's own entries and notes are left out
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the solved grid, or No solution, that the prompts ask for. The expected answer is computed by a backtracking solver in sudoku.py from the givens, which are typed by hand in each verifier from the screenshot. The nine-line answer and No solution are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all nine rows exactly
- Corner cases: If a given was mistyped from the screenshot the expected grid would be wrong, and nothing in the code checks the typed givens against the image. "No solution" must match exactly in case and wording. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] caption-writer

**Decision: Drop. The hint pattern is invented for this one game, so no real person needs this skill; a general version (a plain-English hint) could not be checked by code**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, pixel puzzles

Skill summary: It looks at two nearly identical small pictures and writes a short hint, such as "red in top-left", that tells a player which of the two is the right one

Background (non-technical general description): Think of a children's game: the screen shows two pictures of a mushroom that look almost the same, plus a hint such as "red in the top-left corner". The player has to tap the mushroom the hint describes. Someone making this game needs a hint for every level that is true for the right picture and wrong for the other one. The hints must be written in a fixed pattern the game understands, which is summarized in the skill

### [ ] Task prompt

- Example: I'm making a little pixel puzzle game. Each level shows two sprites and a clue, and the player taps the sprite the clue describes. Level 1 is mushroom_a.png against mushroom_b.png, and the clue should point to mushroom_a. Can you write it?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The hint must follow this one game's own pattern, a color plus a place such as "red in top-left", using only the game's 8 colors; that pattern exists only in this game
    - Why bundle: Anyone who makes pixel puzzle games can use it, and it can work together with other game design skills
- Unique and specific to the task prompt: No
  - Reason: It works for any pair of 6 by 6 sprites
- Reasonable: No
  - Reason: Only the maker of this one game would ask, and the hint pattern is invented for the task
- Why this specific skill: The game's parser only accepts the clue language written in the skill
- Could other common skills do it: No
  - Reason: Other skills would not know the clue grammar or the regions, and the parser would reject free text

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the clue is true of the answer sprite and false of the decoy. There is no single expected answer: the PNGs are read in sprites.py and the clue is evaluated by the grammar in captions.py, so any right clue is accepted. The clue language is in the skill
- Too vague, what it would miss: Not too vague; every fact must be true of the answer sprite and at least one false of the decoy, and a clue that fits the decoy is rejected
- Corner cases: The parser is looser than the skill: it accepts color letters such as R, "in the", other letter case and a hyphen written as a space, so a clue the real game might reject is accepted. A fact such as "red in top left" is read as the same region. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] ce52-dungeon-replay-checker

**Decision: Drop. The game is invented, so only its makers would ask, and following moves on a grid is a short coding exercise any model can do without the skill**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, game replay

Skill summary: Given a small maze map and a list of a player's moves (up, down, left, right), it follows the moves one by one and says where the player ends up, how many keys and coins they hold, whether they reached the exit, and which moves were blocked

Background (non-technical general description): Think of a simple maze game drawn on graph paper: walls, coins to collect, keys that open locked doors, and an exit. The game saves each play as a list of moves. When a player or tester says the game behaved wrongly, for example gave the wrong number of coins, someone follows the moves on the map by hand to see what should have happened. The game is a made-up one, and its rules are summarized in the skill

### [ ] Task prompt

- Example: Got a bug report from a tester: on level 2 they say the game let them out with the wrong number of coins. I've put the level file and their recorded replay in the folder. Can you replay it by hand and tell me what the end state should be?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one game's own level file, replay log and rules, such as a key being spent on a door and every move after the exit being refused
    - Why bundle: Anyone who tests or moderates runs of the game can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any level and replay of this game, not just this prompt
- Reasonable: No
  - Reason: Only the makers of this one invented game would ask, and the replay is a short script
- Why this specific skill: The refusal rules (walls, edges, locked doors, moves after escape) are the game's own and exist only in the skill
- Could other common skills do it: No
  - Reason: The game is not a known one and its rules are only in the skill, so no other skill can know them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the end state and refused moves the prompts ask for (use case 002 asks about coins, which the Coins line shows). The expected answer is computed from the case's level and replay files by a solver (dungeon.py:expected), not pasted, and the five lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all five lines exactly, so a wrong position, a missed refused move or a wrong key count is rejected
- Corner cases: None found; Rejected is accepted with or without spaces after commas, and a wait after escaping is refused as the skill says (dungeon.py:34)

Feedback from human on verifiers:

TBA

## [ ] ce52-grid-game-replay-validator

**Decision: Drop. Same game and rules as ce52-dungeon-replay-checker; this one only adds drawing the final map, which follows from the same rules, and that task is dropped too, so this one is dropped along with it (both by the same author)**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game replay, checking moves

Skill summary: It replays a list of moves in a small dungeon game with keys, locked doors, coins and an exit, and reports where the player ends up, what they carry, and which moves were not allowed

## [ ] chess-app-move

**Decision: Revise. The chess app and the move rule are invented: the "right" move is a greedy capture rule, not what a chess player would play. Rebuild it on a real chess board and a real engine (Stockfish), so the right move is the engine's best move**

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, chess

Difficulty: TBA
  - Reason: TBA

Skill summary: It reads the chess position from a screenshot of a chess app, picks a move using fixed selection rules, and plays it by clicking on the screen

Background (non-technical general description): Chess apps show a board on screen that players click to move pieces, and the task imitates a person who is mid-game and wants the next move chosen and played for them. It requires reading the position from a screenshot, applying a stated move-choosing rule and clicking the right squares, as a computer-use agent would

### [ ] Task prompt

- Example: It's my move in the game I have open in my chess app. Could you look at the board, pick the move and play it for me?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on one chess app's window, its pixel layout and click rules, and on the skill's own way of choosing a move
    - Why bundle: Anyone who plays in this app can use it to play a move, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any position in the app, not just this prompt
- Reasonable: Yes
  - Reason: Someone may want a move picked and played in their app for them
- Why this specific skill: The agent has to read the screenshot, click the app's pixels and choose by the skill's own rules (mate, then gain after a recapture)
- Could other common skills do it: No
  - Reason: The app is only reachable through the skill's tool and the rules for choosing the move exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the answer names the move the prompt asks for and that the app's record shows exactly that move played by clicks. The expected move comes from a solver (move.py:best_move, python-chess on the session's position, following the skill's rules), not pasted, and the answer line and the click record are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the move exactly and replays the recorded clicks to check that the session was not edited and played exactly that move
- Corner cases: When the rules choose no move, best_move gives None and the expected line becomes Move: None (move.py:expected_answer) with moves [None], while the skill says Move: none and no move played, so that case would reject a right answer; none of the five cases was checked to be one, and whitespace in the answer is removed

Feedback from human on verifiers:

TBA

## [ ] chess-forced-mate

**Decision: Revise. The ground truth comes from a hand-written brute-force search in the verifier, which can be very slow; use a real chess engine (Stockfish, a pinned version) as the ground truth instead, for example by asking it for the mate distance of every legal first move so every mating first move is still listed**

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, chess

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a chess position described in words, it works out the fewest moves in which the player to move can guarantee checkmate, whatever the opponent does, and lists every first move that achieves it

Background (non-technical general description): Chess puzzles in magazines and apps often say "White to move, mate in 2": there is a way to force checkmate in two moves, however the opponent replies. Solvers want to know how fast the win is and which first move starts it, and there can be more than one. Players also ask this about positions from their own games, such as "could I have forced mate there?". The answer is exact, since every possible reply has to be checked

### [ ] Task prompt

- Example: Puzzle from a magazine, White to move. White has the king on e1, rooks on a1 and h1, the queen on e6, a knight on h5 and pawns on b6, d7 and f2. Black has the king on d3, a bishop on h3 and pawns on a6, b4, c3, c7, g7 and g3. How quickly can White force mate, and with which first moves?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill sets its own rules for the position: no castling and no en passant unless the person says so, and a search limit of 4
    - Why bundle: Anyone with a chess puzzle can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any position and any mate depth up to 4
- Reasonable: Yes
  - Reason: People solve chess puzzles and want every mating first move
- Why this specific skill: The rules for castling, en passant, stalemate, the search limit and listing every first move are fixed by the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the fewest mate depth and every first move the prompts ask for. The expected answer is computed by an exhaustive search (mate.py:solve) on the FEN for each prompt, with castling and en passant only where the prompt says so, and the answer lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the depth and the whole sorted list of first moves exactly, so a missing first move, an extra one or a longer mate is rejected
- Corner cases: None found; stalemate and insufficient material are not counted as wins as the skill says, and whitespace is ignored so Mate in:2 is accepted

Feedback from human on verifiers:

TBA

## [ ] crossword-grid-numbering

**Decision: Drop. Crosswords are not a common puzzle, and the task is not clear: it does not solve the puzzle, it only puts the clue numbers on an empty grid, a step every crossword-making tool does automatically, so no one would ask for it**

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, crosswords

Skill summary: Given an empty crossword grid of white and black squares, it puts the clue numbers on the grid the way every newspaper does (going row by row, each square where an across or down answer starts gets the next number) and lists every across and down clue number with how many letters its answer has

Background (non-technical general description): People who make crosswords, from newspaper setters to someone making a small one for an office newsletter, first draw the pattern of black and white squares. Before writing clues they need the clue numbers: every crossword numbers its squares the same way, so "3 Down" always means the same square. They also need to know how many letters each answer has, so they can pick words that fit

### [ ] Task prompt

- Example: I'm making a 5x5 mini for our office newsletter. Every square is white except the top-left and bottom-right corners, which are black. How do the clues get numbered, and how long is each answer?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who makes crosswords can use it, and it can work together with other puzzle skills
- Unique and specific to the task prompt: No
  - Reason: It works for any crossword grid
- Reasonable: No
  - Reason: Crosswords are not a common puzzle, and numbering an empty grid is a step crossword-making tools do automatically
- Why this specific skill: It fixes what an entry is (two or more white squares) and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the numbers and lengths the prompt asks for. The expected answer is computed by number in grid.py from the grid file (use case 001 is typed from the prompt's words and matches). The Across and Down lines are stated in the skill
- Too vague, what it would miss: Not too vague; both lines are compared exactly, so one wrong number or length is rejected
- Corner cases: Lines are compared with no whitespace normalizing, so extra spaces are rejected; a grid with no across entry would expect "Across: " which a stripped reply never matches, but no case has one

Feedback from human on verifiers:

TBA

## [ ] minesweeper-verifier

**Decision: Drop. Replaying a planned list of Minesweeper clicks is a test tool for people who build Minesweeper bots, not an everyday need, and opening cells and spreading through the zeros is a general coding exercise any model can do without the skill; the boards and click lists are made up**

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, minesweeper

Skill summary: It replays a planned click order on a known Minesweeper board and reports which clicks actually opened something, whether the game was won or lost, and how many safe cells ended up open

Background (non-technical general description): Minesweeper is the classic puzzle game in which a player clicks cells on a grid to reveal them while avoiding hidden mines, and numbers show how many mines are adjacent. People who build bots that play the game need a checker that replays the bot's planned clicks to see what really happened, whether the game was won or lost

### [ ] Task prompt

- Example: My minesweeper bot logged its run in bot_run_017.json, the board, its first click and the order it planned to click everything else. Can you replay it and tell me how the run actually went?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone testing a Minesweeper bot can use it, and it works together with other game and log skills
- Unique and specific to the task prompt: No
  - Reason: It works for any 5x5 board and click order
- Reasonable: No
  - Reason: It is a test tool for Minesweeper bot builders, not a realistic everyday task
- Why this specific skill: What counts as a reveal (clicks a flood already opened are passed over) and where the game ends come from the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the replay the prompt asks for. The expected lines are computed from the case's board and click order by game.play in game.py and replay.py, and the three lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the reveal list, the result and the open count exactly
- Corner cases: A win is hard-coded at 21 open cells (game.py:25), which is right only for 4 mines, as every case has. Spaces around commas are tolerated. A click order that does not list every covered cell raises an error rather than being judged

Feedback from human on verifiers:

TBA

## [ ] puzzle-solver

**Decision: Drop. The block-puzzle game and its level files are made up, and checking which piece fills the gap is a few lines of code (compare the gap's cells with each piece's cells, shifted to the corner) that the skill spells out and any model can do without it; it is game-developer work, not an everyday need**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, block puzzle

Skill summary: It looks at a level of a block-puzzle game and finds which of the offered pieces fill the board's gap exactly

Background (non-technical general description): This is a made-up block-puzzle game in which each level has a board with one gap and a tray of pieces, and a piece that fills the gap exactly solves the level. Game designers and testers need to check that a level has a valid solution before releasing it

### [ ] Task prompt

- Example: Which of the pieces offered in level 7 fills the gap on the board exactly? The level file is attached. I'm checking the level is solvable before I ship it.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It depends on the game's own level file format and its rule that a piece is never rotated or mirrored
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any level file of this game, not just the level in the prompt
- Reasonable: No
  - Reason: The game is made up, and the check is a few lines of code
- Why this specific skill: The level file format and the no rotating or mirroring rule belong to this game
- Could other common skills do it: No
  - Reason: The file format and the rule that pieces only slide are only in the skill, so a general agent could wrongly allow rotation

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It asks which pieces fill the gap, and the expected names are computed from the level file by a solver (shapes.py with checks.fits) that compares the shifted cell sets. The answer format (names one per line in any order, or none) is stated in the skill
- Too vague, what it would miss: Not too vague; the set of names must match exactly, so a piece that only fits turned or mirrored, or a different shape with the same cell count, is rejected
- Corner cases: None found; names and none are compared without case, and the order is free. A name listed twice would be rejected

Feedback from human on verifiers:

TBA

## [ ] shape-scene-qa

**Decision: Drop. A test of the model's vision rather than a need for a skill: counting and placing colored shapes in a computer-generated picture (like the CLEVR research benchmark) depends only on how well the model sees, and the skill only defines "left of" and "nearest"**

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, shape pictures

Skill summary: It answers questions about the colored shapes in a picture, such as how many red shapes sit left of the big blue square or what color the shape nearest a circle is

Background (non-technical general description): This is a visual question-answering task of the kind used to test image understanding: a simple picture of colored shapes is shown, and questions ask about counts, colors and positions relative to other shapes. Questions of this style are used in research on whether AI systems can reason about what they see

### [ ] Task prompt

- Example: My daughter's worksheet asks "How many circles are to the left of the green square?" and she says 3. Can you check? Picture attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a worksheet or puzzle of colored shapes can use it, and it can work together with other image skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about the shapes in a picture like this
- Reasonable: No
  - Reason: It tests the model's vision, not a skill
- Why this specific skill: It fixes how positions are measured (by centers, left of compares x only) and what form each answer takes
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one answer the prompt asks for. The expected answer is computed from the attached PNG by the pixel detector in verifiers/detect.py and the rules in questions.py, with the question pasted in each verifier file. The Answer line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the answer exactly, such as a count in digits, yes or no, or a lowercase color or shape
- Corner cases: None found; a tie for nearest would raise IllPosed in questions.py rather than give a wrong key. The key depends on the detector reading the pictures right, for example when shapes touch

Feedback from human on verifiers:

TBA

## [ ] tetris-verifier

**Decision: Drop. Interesting but not a real need: no player asks an AI where to drop a piece in a game played for fun; it is a visual reasoning test of the model (read the board from a screenshot, then search every rotation, column and order of the coming pieces) rather than a skill, like shape-scene-qa, and the puzzle-mode scoring is the author's own**

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, block puzzle

Skill summary: It looks at a screenshot of a falling-block puzzle board, along with the piece in hand and the pieces coming next, and works out the best place to drop the current piece

Background (non-technical general description): Tetris is a well-known falling-block puzzle game in which pieces of seven shapes drop onto a grid and complete rows disappear. Players and game-playing programs must decide where to place each piece, looking at the board and the upcoming pieces. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Stuck on today's puzzle in my block game. I have a T piece to drop, and the last two pieces are an O and an I but the game won't say which comes first. Where should the T go so I end with the fewest blocks on the board? Screenshot attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill depends on this one puzzle's own rules: a 10 by 8 board, rotations counted clockwise, columns counted from 1, and a score of cells left in the worst piece order
    - Why bundle: Anyone who plays this kind of block puzzle can use it, and it can work together with a skill that reads screenshots
- Unique and specific to the task prompt: No
  - Reason: It works for any board screenshot and any pieces still to come
- Reasonable: No
  - Reason: No user would do this; it is a visual reasoning test for a model
- Why this specific skill: The best drop is defined by the worst order of the hidden pieces, which is only in the skill
- Could other common skills do it: No
  - Reason: General knowledge of the falling-block game does not give the 10 by 8 board, the worst-order scoring, or the rotation and column numbering, so they exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the drop the prompt asks for and accepts any drop that the exact worst-case search (search.grade) rates optimal (drops.py:44). But the board is typed into each verifier_00N.py by hand from the screenshot, so a misread screenshot would not be noticed. Rotation and Column lines are stated in the skill
- Too vague, what it would miss: Not too vague; it replays the exact adversarial search and rejects a drop that is not optimal or not a legal drop for the piece
- Corner cases: None found; equal drops such as the O's rotation 0 and 2 are all graded by score so both are accepted. Only the Rotation and Column lines are allowed, any extra line is rejected

Feedback from human on verifiers:

TBA

## [ ] tic-tac-toe-best-move

**Decision: Drop. Textbook game search (minimax) any model writes without the skill, which only says to try every move and how to write the answer; like tetris-verifier, no one asks an AI for their move in a game played for fun, and one case is a developer checking a bot**

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, tic-tac-toe

Skill summary: It works out the best next move for the player to move in a tic-tac-toe game in progress, on a small or larger board, by searching through every way the game could go

Background (non-technical general description): Tic-tac-toe is the familiar two-player game of placing X and O marks on a grid to get a line of them, played here on the classic 3 by 3 board and a larger 4 by 4 board. Anyone playing or building a game player would want to know the strongest move from a given position

### [ ] Task prompt

- Example: Playing noughts and crosses with my niece and she's got me stuck. I'm X and it's my turn. The top row is O, O, X from left to right. The middle row is X, then an empty centre, then O. The bottom row is empty, X, empty. Where should I go?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone can ask for the best move in a tic-tac-toe game, and it can work together with other game skills
- Unique and specific to the task prompt: No
  - Reason: It works for any 3 by 3 or 4 by 4 position
- Reasonable: No
  - Reason: Textbook minimax on a game played for fun, not a real need
- Why this specific skill: It makes the agent search the whole game with code and fixes how a win, draw or loss is ranked and how cells are named
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one best move the prompt asks for. The expected move is computed by a full game search (ttt.py:value) from the board, which is typed into each verifier_00N.py from the prompt; the code asserts exactly one best move per board. The Move line and cell names are stated in the skill
- Too vague, what it would miss: Not too vague; it compares the cell exactly, and a move that only draws where another wins is rejected
- Corner cases: None found; the check is case-insensitive (ttt.py:84) so MOVE: B2 would be accepted, which is harmless. Boards with several equal best moves are not in the cases

Feedback from human on verifiers:

TBA

## [ ] word-guess

**Decision: Drop. Refereeing a Wordle-style game is developer testing (four of five cases test the person's own game code) and a game played for fun, like tetris-verifier and tic-tac-toe; the game itself marks the tiles, and the rules are well known**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, word games

Skill summary: It referees one game of a five-letter word-guessing game, marking each guess, rejecting ones not allowed, and saying whether the word was solved and in how many attempts

Background (non-technical general description): Five-letter word-guessing games, made famous by Wordle, ask a player to find a hidden word in a limited number of tries, with each guess marked to show which letters are right. A referee program for such a game decides whether guesses are allowed and how each is marked. The task uses a version of those familiar rules

### [ ] Task prompt

- Example: I'm writing tests for the word game I'm building and need the expected tiles for one game. The hidden word is plant, and the guesses were typed in this order: alarm, xqzvy, plan, slant, giant, blank, plane, PLANT, plant. My allowed word list is attached. What should each guess show, was the game won, and in how many attempts?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The game's own rules: six scored attempts, invalid guesses cost nothing, later guesses are unplayed, and the marks are named HIT, NEAR and MISS
    - Why bundle: Anyone building or testing a five-letter word game can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any hidden word, guess list and word list
- Reasonable: No
  - Reason: Developer testing of a game played for fun; the game itself does it
- Why this specific skill: The handling of invalid and unplayed guesses and the repeated-letter marks follow this game's own rules
- Could other common skills do it: No
  - Reason: The run has no source for this game's rules, such as invalid guesses not using an attempt or the unplayed status, so another skill would have to guess them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each guess's marks, whether the game was solved and the attempts. The expected lines are computed by code (rules.py, written apart from the student's code) from the guesses in the prompt and the attached words.txt. Every line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every guess line, Solved and Attempts are compared exactly
- Corner cases: None found; the cases cover capitals (Llama, TRACE), a guess not in the list (shpee), a four-letter guess (plan), repeated letters (creep, geese) and guesses after the game is over (including the invalid qq)

Feedback from human on verifiers:

TBA

## [ ] word-ladder

**Decision: Drop. A word puzzle played for fun (a bet, a classroom wall, a book club challenge) and the textbook breadth-first search exercise (the classic word ladder interview problem); what counts as a real word depends on the author's word list**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, word puzzles

Skill summary: It finds the shortest chain of real four-letter words that gets from one word to another by changing one letter at a time, or shows that no such chain exists

Background (non-technical general description): A word ladder is a classic word puzzle, invented by Lewis Carroll, in which one word is turned into another by changing a single letter at a time, with every step being a real word. Puzzle makers and players want the shortest such chain. The task uses a standard list of valid words for the game

### [ ] Task prompt

- Example: Settling a bet with my partner: what's the shortest word ladder from LOVE to HATE, changing one letter at a time?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on one fixed dictionary, the 3,903 four-letter ENABLE words that come with the skill, and no other word list is allowed
    - Why bundle: Anyone who plays or sets word ladders can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any pair of four-letter words
- Reasonable: No
  - Reason: A word puzzle played for fun and a textbook search exercise
- Why this specific skill: Whether a ladder exists and how short it is depends on the exact word list, which the skill supplies
- Could other common skills do it: No
  - Reason: The run has no internet access, and the word list exists only in the skill; another list would give different shortest ladders or no ladder

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the answer is a shortest ladder, or No ladder. The expected length comes from a breadth-first search in ladder.py over words.py, which its docstring says is the same list as the skill's dictionary. Any shortest ladder passes, as the skill says, and for cases 002 and 003 a pasted ladder is asserted to be shortest. The format is in the skill
- Too vague, what it would miss: Not too vague; it checks the two ends, every word in the dictionary, one letter changed per step, no repeats and the exact length
- Corner cases: It lowercases the answer before checking, so an uppercase ladder passes though the skill says lowercase. Case 004 (aqua to hurl) depends on the search result and is "No ladder" only if no path exists

Feedback from human on verifiers:

TBA

## [ ] word-search-coordinate-solver

**Decision: Drop. Word search generators already print the answer key with the puzzle, and finding each word in all 8 directions from every cell is a textbook grid-search exercise any model does without the skill; a puzzle like crossword-grid-numbering**

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, word puzzles

Skill summary: It makes the answer key for a word search puzzle by finding where each listed word starts and ends in the grid and which way it runs, or noting that it is not there

Background (non-technical general description): A word search is a familiar puzzle where words from a list are hidden in a grid of letters, running in straight lines in any direction. Teachers and puzzle makers produce an answer key that says where each hidden word is. The task asks for that key from a printed puzzle

### [ ] Task prompt

- Example: I made this word search for my second graders and need an answer key. For each word in the bank, where does it start and end, and which way does it run? I have a feeling the generator dropped one of the words, so tell me if any are missing.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows a fixed printout layout (title, spaced capital letters, WORD BANK) and its own key conventions: counting from 1, map directions and a set rule for choosing between repeated spots
    - Why bundle: Any teacher or puzzle maker can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any word search printout, not just this prompt
- Reasonable: No
  - Reason: Generators already print the key; a textbook grid search
- Why this specific skill: When a word fits in several places or reads both ways, the key must pick one spot, and only the skill's rule says which
- Could other common skills do it: No
  - Reason: Another skill could find the words but not know which spot, which direction name or which numbering to give when there are several

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every bank word's start, end and direction. The expected key is computed by a solver (rules.py) from the attached puzzle with the skill's cell and direction order. The line format is in the skill. It does not enforce the order of the lines or the exact wording, which the skill does state
- Too vague, what it would miss: Somewhat lenient on format: it compares the set of (word, four numbers, direction) and ignores line order, so a key in the wrong order or written as "1 2 3 4 E" passes. The positions themselves are compared exactly
- Corner cases: A trailing period or lower-case direction is accepted, while a line with extra text after the direction is rejected. The palindrome puzzle (003) depends on the earlier-end rule, which the solver follows

Feedback from human on verifiers:

TBA
