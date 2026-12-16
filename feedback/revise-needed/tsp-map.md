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
- Merged: yes (caption-writer's files left out; on the merged branch the 10-case check passes for all nine tasks)
- What changed: cases 006-010 added (prompt-only, no files): 006 seven flower drops by bike, where nearest-first is longer; 007 a geocache loop where rounding the exact total gives 229 m, not 228 m from rounded legs; 008 eight vending machines; 009 a night guard's patrol measured from the gatehouse, two points west; 010 four towers on a straight promenade and a kiosk off it. Every case gives the places as metres east and north on a grid. Skill and solver unchanged.
- Review points it touches: Decision (Revise: give real addresses or places and use a real map, not metres on a grid): not addressed; all five new cases give coordinates in metres. Task prompt: five more prompts, written as a florist, a scout leader, a campus restocker, a forwarded site manager and a lifeguard.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Revise: people give addresses or pick places on a map, not metres on a grid; use a real map | Still holds: all ten prompts give positions as metres on a grid or plan, and no case uses a map or real places |
| Task prompt | Too structured: every prompt gives coordinates in metres | Still too structured. 006: "Our street map is in metres from the station clock, east then north. The shop is at 410, 260." A florist does not have street coordinates; 009 (offsets from the gatehouse) and 010 (distances along a promenade) are the closest to how people describe places |
| Skills | Bundle; Euclidean legs rounded to the metre (half up) before adding, try every order | Unchanged (`skill/shortest-tour/SKILL.md`, no diff since 5e473e8e4); still positions on a flat grid |
| Verifier | Held-Karp on rounded legs in route.py from the places typed in from the prompt; any shortest route accepted | Unchanged route.py; 006-010 are the same five-line verifier with PLACES copied from each prompt (checked: names and positions match the prompts). No rule checked that the skill doesn't state |
| Use cases | 001-005 | 001-010, prompt-only. Recomputed: the rounding trap changes the answer in 007 (228 vs 229 m exact), 009 (836 vs 837) and 010 (1220 vs 1221); nearest-first is longer in 006 (1305 vs 1246) and 010 (1267 vs 1220). 008 is weak: nearest-first gives the shortest 1118 m and rounding the exact total also gives 1118, so it only adds a place (8). 010's shortest route is the obvious walk out along the line and back by the kiosk. Same template throughout: places as numbers on a grid |
| Difficulty | TBA | Low: at most 8 places (7! orders), a small script solves every case; the only traps are leg rounding (3 of 10 cases) and nearest-first (6 of 10) |

- Open points from the staff review: real places / real map instead of grid metres (Decision, Task prompt): still open; every prompt in `tasks/tsp-map/use-cases/001.json`-`010.json` gives metres on a grid, and SKILL.md:3 still says "given their positions on a plan or grid in metres". Name matching (route.py spelling(), "Truck (start)" rejected): unchanged, still as described.
- New problems: 008 changes no answer under either plausible mistake (nearest-first and rounding the exact total both give 1118 m), so it tests nothing beyond 001-007.
- **Suggested decision: revise-needed** — The PRs added five more grid-coordinate cases and left the skill and the review's main point (real places and a real map) untouched; 008 should also be replaced.
