# [ ] tsp-map

**Decision: Revise. The need is real (visit a few stops, such as open houses, survey stakes or errands, by the shortest round trip), but nobody gives their stops as metres on a grid: the person should give real addresses or places, or pick them on a map, and the agent should use a real map (street distances or travel times) to find the best order**

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, route planning

Difficulty: TBA
  - Reason: TBA

Skill summary: It finds the shortest round trip that visits a handful of places once each and returns to the start, given their positions on a flat plan

Background (non-technical general description): This is the travelling salesman problem, a classic route-planning puzzle of finding the shortest round trip that visits every place once and returns to the start. It is relevant to anyone planning a delivery, a drone flight or a warehouse picking route over a small set of locations

## [ ] Task prompt

- Example: Planning tomorrow's drone inspection at the wind farm. The drone takes off from the base, photographs turbines T1 to T4 and comes back to the base. On the site grid, in metres east and north of the gate, the base is at 289 east 27 north, T1 at 370 east 47 north, T2 at 300 east 93 north, T3 at 30 east 157 north and T4 at 454 east 247 north. What's the shortest loop, and how long is it?
- Natural or too structured: Too structured
  - Reason: Every prompt gives the stops as coordinates in metres on a grid, which nobody has; people give addresses or point on a map

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who plans a round trip over a few places can use it, and it can work together with mapping or planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any small set of places on a grid
- Reasonable: Yes
  - Reason: Drone paths, picking routes and errands are real round trip problems
- Why this specific skill: Legs are rounded to the metre before adding, which changes the lengths
- Could other common skills do it: No
  - Reason: Trying every order is general knowledge, but the leg rounding with a half rounding up is only in the skill and changes the reported length

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks a shortest round trip and its length. The expected length is computed by Held-Karp on the rounded legs in route.py from the places typed in from the prompt, any shortest route is accepted, and the Route and Length lines are in the skill
- Too vague, what it would miss: Not too vague; it recomputes the length of the route given and requires it to equal the shortest and to match the Length line
- Corner cases: Place names are compared with case and a leading "the" ignored (route.py:72), so "Stake 1" must be written as that, and a name with extra words such as "Truck (start)" is rejected. Ties and either direction are accepted. The half rounding up is done in integers (route.py:12-15)

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added (prompt-only, no files): 006 seven flower drops by bike, where nearest-first is longer; 007 a geocache loop where rounding the exact total gives 229 m, not 228 m from rounded legs; 008 eight vending machines; 009 a night guard's patrol measured from the gatehouse, two points west; 010 four towers on a straight promenade and a kiosk off it. Every case gives the places as metres east and north on a grid. Skill and solver unchanged.
- Review points it touches: Decision (Revise: give real addresses or places and use a real map, not metres on a grid): not addressed; all five new cases give coordinates in metres. Task prompt: five more prompts, written as a florist, a scout leader, a campus restocker, a forwarded site manager and a lifeguard.
- Your update:
