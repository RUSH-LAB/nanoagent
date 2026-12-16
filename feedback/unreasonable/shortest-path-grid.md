# [ ] shortest-path-grid

**Decision: Drop. A textbook coding exercise (the cheapest path on a grid of digit costs and walls, Dijkstra's algorithm, which the skill names) any model solves without the skill; the grids are made up, and no real person has their route as a grid of digits**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, grid routing

Skill summary: It finds the cheapest route across a grid of cell costs with walls from a start cell to a target cell, or says that no route exists

Background (non-technical general description): Finding the cheapest route across a grid where each square has a cost and some squares are blocked is a classic problem in computer science, used in route planning, robot navigation and games. The task asks for the cheapest path between two cells, or a statement that none exists

## [ ] Task prompt

- Example: The attached grid is a little cost map, digits are the cost of each cell and # is a wall. What's the cheapest way from the top-left corner to the bottom-left corner? Moves are up, down, left or right only.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a cost grid, such as a game map, a robot floor plan or a puzzle, can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any grid.txt of costs and walls
- Reasonable: No
  - Reason: A textbook shortest-path exercise on made-up grids
- Why this specific skill: It fixes the cost convention (the start and target cells count) and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cost and the path the prompt asks for. The expected cost comes from the Dijkstra in verifiers/grid.py run on the case's grid.txt, and any valid path of that cost is accepted. The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; the minimum cost must match exactly and the path must start and end right, stay on open cells, move one step at a time, not repeat a cell and add up to the cost
- Corner cases: Case 002 says "the toll for stepping on that square", which could mean the start is free, but the verifier counts the start cell as the skill says. The Path line check also allows missing spaces such as "(0,0)(1,0)", which the skill's format does not show

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #68 (TheMissingPower, ll151): Add ca-overtime-payroll and whs-handicap-index
- Merged: no: its checks fail on the merged result. On a merge into this branch, complementary-or-contrastive cases 006-010 cannot compute EXPECTED (verifier_006.py: phonology.solve(*WORDS, "k", "q") raises "ValueError: too many values to unpack (expected 2)", the same in 007-010): they are written against the solver the staff rebuilt after the PR's base (47d2a858e, 7cf3bca14), and use the made-up-language word sets the staff Revise decision replaces. The PR is one commit and is not merged in part; on the same trial merge the 10-case check passes for ca-overtime-payroll, whs-handicap-index, shortest-path-grid and word-ladder. The same commit is also in #71.
- What changed: prompts of 001-005 no longer restate the skill's rules (for example 001 drops "digits are the cost of each cell and # is a wall ... Moves are up, down, left or right only"); cases 006-010 added with larger maps: 006 a 40 by 60 strategy-game terrain map with a river crossed at three bridges, 007 a warehouse floor with a free conveyor lane that leads nowhere, 008 an ice puzzle level with many equally cheap routes, 009 an office floor with the target given as halfway down the right-hand wall, 010 a 61 by 61 weighted maze.
- Review points it touches: Decision (Drop: a textbook Dijkstra exercise on made-up digit grids no real person has): not addressed; the new cases are larger grids of the same kind. Task prompt: 001-005 no longer restate rules.
- Your update:

### PR #71 (chengostalgic, jc270; with TheMissingPower, ll151): Complete ten team tasks with deterministic verifiers and ten cases each
- Merged: no: merging it into this branch conflicts in content in tasks/complementary-or-contrastive/verifiers/phonology.py, verifier_002.py, verifier_003.py and verifier_005.py, the staff rebuild on real languages (47d2a858e, 7cf3bca14) against the student's revision of the old made-up-language version; resolving would mean choosing between staff and student content, so the merge was aborted. (Its modify/delete conflict on tasks/deadlock-doctor/verifiers/snapshot.py, a task the staff deleted, would have kept the deletion.) The PR also contains #68's commit, whose complementary-or-contrastive cases 006-010 fail on this branch. Checked on the PR branch itself, the 10-case check passes for database-crash-recovery, trace-router-packet and file-permission-check; chess-forced-mate's new cases 006-010, put on this branch next to the staff's Stockfish solver, pass the 10-case check with all ten cases.
- What changed: everything #68 changed (prompts 001-005 without restated rules, larger maps in 006-010), plus grid.py accepts any spacing inside (row, col) cells and rejects an empty answer block.
- Review points it touches: Decision (Drop: a textbook Dijkstra exercise on made-up digit grids): not addressed. Verifier: the Path line's parsing is looser about spaces, and an empty answer is named.
- Your update:
