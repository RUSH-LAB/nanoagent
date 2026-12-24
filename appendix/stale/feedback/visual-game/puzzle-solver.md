# [ ] puzzle-solver

**Decision: Drop. The block-puzzle game and its level files are made up, and checking which piece fills the gap is a few lines of code (compare the gap's cells with each piece's cells, shifted to the corner) that the skill spells out and any model can do without it; it is game-developer work, not an everyday need**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, block puzzle

Skill summary: It looks at a level of a block-puzzle game and finds which of the offered pieces fill the board's gap exactly

Background (non-technical general description): This is a made-up block-puzzle game in which each level has a board with one gap and a tray of pieces, and a piece that fills the gap exactly solves the level. Game designers and testers need to check that a level has a valid solution before releasing it

## [ ] Task prompt

- Example: Which of the pieces offered in level 7 fills the gap on the board exactly? The level file is attached. I'm checking the level is solvable before I ship it.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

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

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It asks which pieces fill the gap, and the expected names are computed from the level file by a solver (shapes.py with checks.fits) that compares the shifted cell sets. The answer format (names one per line in any order, or none) is stated in the skill
- Too vague, what it would miss: Not too vague; the set of names must match exactly, so a piece that only fits turned or mirrored, or a different shape with the same cell count, is rejected
- Corner cases: None found; names and none are compared without case, and the order is free. A name listed twice would be rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: yes (caption-writer's files left out; on the merged branch the 10-case check passes for all nine tasks)
- What changed: cases 006-010 added, each a level file (level_36, 42, 09, 47, 53 .txt) and a verifier. Skill and solver unchanged.
- Review points it touches: Decision: the drop (a made-up block-puzzle game, a few lines of code the skill spells out, game-developer work) is not addressed: the new cases are more levels of the same game.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Drop: a made-up block-puzzle game, a few lines of code the skill spells out, game-developer work | Still holds: the PR only adds five more levels of the same made-up game; skill and solver are unchanged |
| Task prompt | Natural ("Which of the pieces offered in level 7 fills the gap…") | Natural: 006 "Hey, quick sanity check before tonight's build goes out. Level 36 has that crooked little gap…"; 007 (nephew stuck), 009 (forwarded QA note) read like real messages |
| Skills | Custom: the level file format and the slide-only (no turn, no mirror) rule; not reasonable | Unchanged (`skill/check-level-pieces/SKILL.md`); it still states the whole method (normalize both cell sets, compare), so the "skill" is the solution |
| Verifier | Computed by `shapes.py` with `checks.fits` from the level file; exact set of names, case-insensitive | Same code; each new verifier calls `solve(case, file)` on its own level file. Expected: 006 E, 007 none, 008 A C F, 009 none, 010 B. No rule beyond the skill |
| Use cases | 001-005 | 001-010: 006-010 are bigger trays (5-8 pieces) with more turned/mirrored and same-count decoys (007's A and C are a mirror and a half turn of the gap; 009 says the counts match, answer none; 010 a 7-cell C-shape with a mirrored E and padded B). Different levels, but the same template and the same one-line check |
| Difficulty | Easy for a model with code | Slightly harder (more decoys, larger trays), still a set comparison any agent can script |

- Open points from the staff review: the drop reason (made-up game, trivial check, no everyday need) is still open: no change to the skill, the game or the kind of question; 006-010 are more levels of it (`git diff 5e473e8e4 HEAD -- tasks/puzzle-solver` adds only cases, level files and verifiers).
- New problems: three of ten cases now answer `none` (004, 007, 009), and 007 ("which one is it?") and 009 ("I think she just missed one") presuppose a fitting piece, so the answer pattern leans on "none". Minor: `checks.py` keeps an unused validator (`puzzle_problem`, `tasks/puzzle-solver/verifiers/checks.py:7-8`, 2-4 pieces named A-D, hole 3-6 cells) that every new level violates, and its docstring (line 2) cites `src/plugin/puzzle.py`, which is not in the repo; leftover code, it does not affect scoring.
- **Suggested decision: visual-game** — the PR adds cases but leaves the reason for dropping untouched: a made-up game whose check is a few lines the skill already spells out.
