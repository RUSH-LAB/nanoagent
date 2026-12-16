# [ ] photo-editor

**Decision: Drop. Finding which turn, mirror and color swap make one pixel-art sprite into another is a brute-force puzzle (eight orientations, then read off the color changes) any model can code without the skill; the palette and the engine's operation names are the made-up studio's own, and it is game-developer work, not an everyday need**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, pixel-art sprites

Skill summary: It finds the sequence of simple sprite edits, such as turning, mirroring and swapping colors, that turns one pixel-art sprite into a given variant exactly

Background (non-technical general description): Game developers working with pixel art, meaning small hand-drawn images built from a few colours, often want several versions of one character, such as turned, mirrored or recoloured. Instead of storing each version as a separate file, the game engine can make them at runtime from the original with a few simple operations. The task asks for the operations that give an exact match

## [ ] Task prompt

- Example: I made enemy.png from hero.png in Aseprite a while ago and lost the steps. Our engine can rotate sprites in quarter turns, mirror them and swap palette colors. What do I apply to hero.png to get enemy.png?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the studio's own eight-color palette and the engine's own operations and their wording
    - Why bundle: Any game artist or developer on the team can use it, and it can work together with other sprite skills
- Unique and specific to the task prompt: No
  - Reason: It works for any sprite and variant in this palette, not just these files
- Reasonable: No
  - Reason: It is a brute-force coding puzzle with a made-up palette, and game-developer work
- Why this specific skill: The palette names and colors, clockwise turns and the all-at-once recolor are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know the palette names or the engine's operation names and format, so they cannot write a list the engine takes

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the answer's edits turn the sprite into the variant pixel for pixel, as the prompt asks. The check replays the edits with the engine code in editor.py on the PNG files read in sprites.py, so it needs no pasted answer. The operation wording and the four-edit limit are stated in the skill
- Too vague, what it would miss: Not too vague; every pixel of the result is compared, so a turn or flip that only looks right is rejected. It accepts any valid list of up to four edits, not only the shortest, which matches the skill
- Corner cases: Case and extra spaces in an edit are accepted (edit lowercases the action), and a recolor that maps a color to itself is accepted. An empty answer would pass if the sprite already equals the variant. A recolor with the same color twice is rejected, as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added, each a pair of pixel-art PNGs (slime and slime_ice, banner_red and banner_blue, bat and bat_hanging, hammer and hammer_gold_floor, fish and goldfish_jump) and a verifier for the edits that make one from the other. Skill and solver unchanged.
- Review points it touches: Decision: the drop (a brute-force puzzle over eight orientations and color swaps, the made-up studio's palette and operation names, game-developer work) is not addressed: the skill is unchanged and the new cases are more sprite pairs.
- Your update:
