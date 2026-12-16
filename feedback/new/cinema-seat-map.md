# [ ] cinema-seat-map

**Decision (suggested by AI): done. An everyday request (which seats to book from the app's seat map), with house rules the obvious pick skips (no stranded single seat, no wheelchair space, two-thirds-back row, left on ties), and every answer computed by code from the case's own screenshot**

Author: andrewhamara (ah315), with itamarbaryossef (ib38), PR #64
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: parsing, seat selection from a screenshot

Difficulty: Medium
  - Reason: The agent has to read every seat's state from the screenshot (up to 240 seats, aisles, no row I, a legend that is not seats), then apply six rules with two tie-breaks; in most cases the best row has no allowed block, or the most central block strands a seat, so the obvious pick is wrong

Skill summary: It picks the seats a group should book from a screenshot of a cinema booking app's seat map: side by side, never across an aisle or on a wheelchair space, never leaving a lone seat, as near two thirds back and as central as possible

Background (non-technical general description): Cinema booking apps show a seat map where people tap the seats they want. Groups usually want to sit together in a good row near the middle, and cinemas avoid leaving single seats they can hardly sell. The task is to look at the map and say exactly which seats to book by a fixed set of preferences

## [ ] Task prompt

- Example: Taking the kids to the Sunday matinee, so four of us altogether. Screenshot of the seats attached. Which ones should I grab?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: The seat-choosing rules are one household's preferences (two thirds back, centre by seat numbers, left on ties) and the colors are one booking app's
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any seat map of that app and any group size, not just these prompts
- Reasonable: Yes
  - Reason: Picking seats for a group is a common chore, and the no-lone-seat rule is one cinemas really apply
- Why this specific skill: Without it the agent would pick seats by its own taste; the row, the centring, the stranding rule and the tie-breaks exist only in the skill, as does the app's seat numbering across aisles
- Could other common skills do it: No
  - Reason: A general image-reading skill can read the map but not decide which block the house rules pick

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/seats.py reads each case's own PNG from use-cases/files/ (seat_map, seats.py:42), finds the allowed blocks (blocks, seats.py:61) and picks one by rules 4-5 with their tie-breaks (seats.py:85-87); each verifier only gives the party size from its prompt. Every rule it applies is in SKILL.md
- Too vague, what it would miss: Not too vague; the one Seats line is compared exactly after collapsing whitespace (seats.py:104), so a wrong row, a wrong block, a wrong order or "none" when seats exist is rejected
- Corner cases: The verifier groups rows by exact top pixel and splits aisles at 1.5 seat pitches (seats.py:47, 54), and ignores the printed row letters (it assumes rows run A on with only I skipped); both hold for the ten generated screenshots but would break on a real, anti-aliased or tilted screenshot. A reply listing the seats in another order, or as "G7-G9", is rejected; the skill's format asks for ascending order and ", " separators, so that is stated

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: yes (caption-writer's files left out; on the merged branch the 10-case check passes for all nine tasks)
- What changed: new task, in the PR's words in place of the author's chess-best-move (a duplicate). Skill pick-cinema-seats (pick the seats to book for a group from a screenshot of a cinema booking app's seat map: side by side, never across an aisle, no wheelchair spaces, never strand a lone seat, the row two thirds back, the most central block, no row I); env/; 10 cases each with a seat-map PNG (006 nearly sold out, no six together; 007 twelve rows with no row I; 008 one person where every free seat in the best row would strand another; 009 two equally central blocks, the one further left; 010 the most central four would strand a seat); verifiers/seats.py reads the PNG itself. It passes the 10-case check on the merged branch.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all computed from the screenshot (answers: 001 F6-F7, 002 G7-G10, 003 F12-F14, 004 D6-D7, 005 E4-E8, 006 none, 007 J10-J12, 008 E7, 009 H7-H8, 010 E5-E8). 006-010 differ in substance: 006 the only "none" case; 007 a 12-row IMAX map lettered A-M without I (counting letters gives 13 rows and the wrong best row), where H and G have no block of three, so the further-back tie J10-J12; 008 a single seat where every free seat in row D strands another and C and E tie, so the further-back E7; 009 two equally central pairs in row H, the left one; 010 the most central four (E6-E9) strand a seat each side, leaving a left/right tie. 004 is the only case where the wheelchair rule changes the answer (counting the spaces as free gives D5-D6). Weak: 006's map is a regular every-third-seat-taken pattern (e.g. row A centre `x..xx..x`), not a real nearly-sold-out house, and its "none" follows because the side blocks have only 3 seats. 005, 007 and 010 share one shape: the best row has no block, the tied row behind it has none either, so the row in front wins.
- New problems: the screenshots are generated with flat exact colors from an invented app, and the skill gives the exact RGB values, so the image reading is pixel lookup rather than reading a real app screenshot; realistic enough for the rule, but no case comes from a real booking app. `./run.sh check task=cinema-seat-map` fails only on the expected 001-005 line (the case set has 10).
- **Suggested decision: done** — move from new to done: natural prompts, a real everyday need, rules that change the answer in almost every case, and a verifier that computes every answer from the case's own PNG; 006 could get a more realistic sold-out map.
