# [ ] av-maze-path

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, maze navigation

Difficulty: Medium
  - Reason: The agent has to read the level file, run a shortest-path search, and give both the number of moves and the exact route, then check the route step by step against the map; walls, water and doors change what is walkable, and some levels have no way out at all

Skill summary: It finds the shortest route from the start to the exit of a game level drawn as a text grid, or shows the exit cannot be reached

Background (non-technical general description): Finding the shortest route through a grid map is a classic problem in computer science, used in video games, robotics and puzzles. Game designers lay out levels as text grids with walls, a spawn point and an exit, and want to know the quickest path, or whether the exit can be reached at all

## [ ] Task prompt

- Example: I'm making a little dungeon crawler and level 3's layout is in level3.txt. What's the shortest way from the spawn to the exit? I want to make sure it isn't too quick to run through.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill depends on the game's own level format, where water is never walkable, a door is walkable and S and G mark the spawn and exit
    - Why bundle: Anyone who makes grid games or puzzles can use it, and it can work together with other level or game design skills
- Unique and specific to the task prompt: No
  - Reason: It works for any level file in this format, not just this prompt
- Reasonable: Yes
  - Reason: A level designer needs to know the shortest route and whether the exit can be reached
- Why this specific skill: The level format and the answer format are the game's own, so the agent needs the skill to read the tiles
- Could other common skills do it: No
  - Reason: A general path search skill would not know that water blocks the player and doors do not, or what to output

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the step count and the route the prompts ask for. The expected answer is computed from the case's level file by a breadth-first search in verifiers/maze.py (route.py:31-45), not pasted. Every rule it enforces (two lines, Steps then Route, none for unreachable, any shortest route) is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the step count exactly and replays the route move by move, so a longer route, a route through a wall or water or one that stops short of G is rejected
- Corner cases: A route written as "Route:  RRD" with two spaces is rejected because the prefix removed is "Route: " only (route.py:70-71); the skill's format does not mention extra spaces. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #63 (aidenvierra, ahv5): av- tasks: add use cases 006 to 010 to each of the five tasks
- Merged: yes
- What changed: cases 006-010 added, each a level file and a verifier using the shared solver (route.py), any shortest route accepted: 006 a large boss level (196 moves), 007 a river the player may not be able to cross (river_crossing.txt), 008 a tiny tutorial room (1 move), 009 a vault whose exit looks reachable but is not (Route: none), 010 an arena with pillars and a pool. SKILL.md, env/, cases 001-005 and the solver unchanged.
- Review points it touches: Task prompt: five more prompts; 007 and 009 name the level file, as a level designer who made it would. Difficulty: the review's reason (walls, water and doors change what is walkable, some levels have no way out) now also covers a much larger map (006) and a trivial one (008).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (box not ticked) | Still holds: only cases 006-010 were added; SKILL.md, maze.py, route.py and 001-005 are unchanged. |
| Task prompt | Natural level-designer questions about a level file | Still natural: "The final boss level is finally done and it's huge. Before I tune the timer I need to know the absolute minimum number of moves..." (006). 007 asks without knowing whether water is walkable, which the skill settles. |
| Skills | solve-maze: tiles (wall, water, door), 4-way moves, count moves, fixed Steps/Route format | Unchanged. |
| Verifier | BFS in maze.py/route.py computes the answer from the level file; any shortest route replayed | Unchanged and still code-computed from each case's own file (verifier_006-010.py call `expected(case, file)`, route.py:43). Computed answers: 006 196, 007 38, 008 1, 009 none, 010 26. No rule beyond the skill. |
| Use cases | 001-005 | 001-010. Different in substance: 006 a 51x31 level with doors and water (196 moves); 007 a river whose only crossing is a 2-tile gap far from the straight line, then a detour round a wall to G; 009 an exit pocket that touches the corridor only diagonally, so unreachable. Weak: 010's answer equals the Manhattan distance (26), going straight down column 1 then along row 9, so the pillars and pool never matter; 008 is S next to G (1 move), a trivial check of the skill's "1 move" sentence. 010 also repeats 005's arena theme and 009 repeats 002's unreachable role. |
| Difficulty | Medium | Medium overall; 006 is harder (long route that is hard to trace by eye), 008 and 010 are easy. |

- Open points from the staff review: the extra-space strictness is still open: `Route:  RRD` leaves `" RRD"` after removing `"Route: "` (route.py:68), which fails the `[UDLR]+` match (route.py:70); the skill's format does not mention spaces.
- New problems: none beyond the two weak cases above. (`./run.sh check task=av-maze-path` could not run here: the worktree has no `.venv`; the answers above were computed by importing route.py.)
- **Suggested decision: done** — the solver and skill are unchanged and every new answer is computed from the case's own level file; 006, 007 and 009 add real variety, while 008 and 010 are easy and could be replaced by levels where the obstacles change the answer.
