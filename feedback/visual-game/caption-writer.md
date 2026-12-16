# [ ] caption-writer

**Decision: Drop. The hint pattern is invented for this one game, so no real person needs this skill; a general version (a plain-English hint) could not be checked by code**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, pixel puzzles

Skill summary: It looks at two nearly identical small pictures and writes a short hint, such as "red in top-left", that tells a player which of the two is the right one

Background (non-technical general description): Think of a children's game: the screen shows two pictures of a mushroom that look almost the same, plus a hint such as "red in the top-left corner". The player has to tap the mushroom the hint describes. Someone making this game needs a hint for every level that is true for the right picture and wrong for the other one. The hints must be written in a fixed pattern the game understands, which is summarized in the skill

## [ ] Task prompt

- Example: I'm making a little pixel puzzle game. Each level shows two sprites and a clue, and the player taps the sprite the clue describes. Level 1 is mushroom_a.png against mushroom_b.png, and the clue should point to mushroom_a. Can you write it?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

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

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the clue is true of the answer sprite and false of the decoy. There is no single expected answer: the PNGs are read in sprites.py and the clue is evaluated by the grammar in captions.py, so any right clue is accepted. The clue language is in the skill
- Too vague, what it would miss: Not too vague; every fact must be true of the answer sprite and at least one false of the decoy, and a clue that fits the decoy is rejected
- Corner cases: The parser is looser than the skill: it accepts color letters such as R, "in the", other letter case and a hyphen written as a space, so a clue the real game might reject is accepted. A fact such as "red in top left" is read as the same region. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added (006-010.json, verifier_006-010.py, a pair of PNG pictures per case: a good and a wormy apple, a die showing five and four, a plain frog and a frog prince, a fish facing left and right, a tree with and without a star), each a clue true of one picture and false of the other. The task's folder is no longer in tasks/ on this branch, so these would be the only files of it.
- Review points it touches: Decision: the drop (the hint pattern is invented for one game; a general hint could not be checked by code) is not addressed: the skill is unchanged and the new cases use the same hint pattern.
- Your update:
