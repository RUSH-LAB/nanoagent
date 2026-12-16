# [ ] cinema-seat-map

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:


## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: new task, in the PR's words in place of the author's chess-best-move (a duplicate). Skill pick-cinema-seats (pick the seats to book for a group from a screenshot of a cinema booking app's seat map: side by side, never across an aisle, no wheelchair spaces, never strand a lone seat, the row two thirds back, the most central block, no row I); env/; 10 cases each with a seat-map PNG (006 nearly sold out, no six together; 007 twelve rows with no row I; 008 one person where every free seat in the best row would strand another; 009 two equally central blocks, the one further left; 010 the most central four would strand a seat); verifiers/seats.py reads the PNG itself. It passes the 10-case check on pr-64. Not merged only because of the rest of the PR.
- Review points it touches: every field is empty (new task).
- Your update:
