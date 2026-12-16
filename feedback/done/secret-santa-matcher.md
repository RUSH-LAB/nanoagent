# [ ] secret-santa-matcher

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, gift exchange

Difficulty: Medium
  - Reason: The agent has to turn the story into who may not draw whom (last year's draw counts only one way, a request only as stated), search for a draw, and when people open presents in a circle keep only one loop through everyone; two of the five cases have no valid draw, which has to be shown rather than guessed

Skill summary: A family, office or group of friends asks for their Secret Santa draw: who buys a gift for whom, with nobody drawing their partner, anyone they live with or the person they had last year, and honouring requests such as "Zoe asked not to get Jon"; when presents are handed round in a circle the draw must be one loop through everyone; it finds a valid draw or shows none exists; for example, Kai, his wife Lena, his parents Gus and Hana and his brother Ivan who lives with them cannot be drawn, because the three in one house can only give to Kai and Lena

Background (non-technical general description): Secret Santa is a common holiday gift exchange in which each participant is secretly assigned one other person to buy a gift for. Organizers in families, offices and friend groups usually add exclusions, such as couples or housemates not drawing each other and avoiding repeats of last year's pairings

## [ ] Task prompt

- Example: Can you sort out our family Secret Santa? It's Grandma Rosa, Leo, Jade, Finn, Gia, Hugo, Maya and Cyd. We open presents in a circle, each person handing theirs to their recipient, who opens and then gives theirs, so it has to be one big chain through all eight. Finn and Gia are married, and so are Hugo and Maya, so no spouses drawing each other. Rosa, Leo and Jade all live together, so none of them should get each other either. And nobody should get the same person as last year: Cyd had Rosa, Finn had Leo, Maya had Cyd and Leo had Hugo.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any family, office or friend group can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any gift exchange with couples, households, last year's draw or requests
- Reasonable: Yes
  - Reason: Drawing a Secret Santa with constraints is a real need, and some groups have no valid draw
- Why this specific skill: It fixes how the rules are read: last year's draw only counts in one direction, a request only as stated, and one loop against any pairing
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for. The expected answer is computed by the solver in verifiers/santa.py from the people and exclusions pasted in each verifier file, and any valid assignment is accepted. Impossible is right only when the solver finds none (santa.py:answer). The format is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks that everyone gives and gets once, nobody draws an excluded person, and that a one loop case is one loop. It would not accept a draw with two small loops when one loop is needed
- Corner cases: None found; names are case sensitive, and the only alias is "Grandma Rosa" for Rosa in case 001. By my reading case 003 has no valid single loop, so Impossible is the right answer there

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #99 (jackdzi, jd125): add cases 006-010 for baseball-elimination-proof, chord-chart-transpose, crossword-grid-numbering, degree-audit-checker, secret-santa-matcher
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json and verifiers/verifier_006-010.py added (no files, as in 001-005: each verifier lists the group and the ruled-out pairs from its prompt and solves with the shared santa.py); skill, solver and cases 001-005 unchanged. 006 six friends in one loop, last year's draw rules out only the same giver to the same person (read both ways, no draw exists); 007 a six-person family where two people can each receive only from the same giver: Impossible; 008 ten people over two households with couples, four of last year's draws and a request; 009 an office swap where mutual pairs are allowed; 010 a book club loop with a member who dropped out still in last year's draws
- Review points it touches: Verifier, Corner cases: adds a second Impossible case (007, after 001-005's) with a different cause, a mutual pair allowed outside a loop (009) and a departed member in last year's draws (010). Task prompt: five more prompts
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (box unticked, no decision line); review found no problems | Still holds: PR #99 only added cases 006-010 and their verifiers; skill, santa.py and 001-005 unchanged |
| Task prompt | Natural (001 family circle) | Natural: "Doing the Christmas draw for my side of the family and my head is spinning. It's Uncle Ray, Aunt June and their son Toby..." (007); 010 is a forwarded group-chat message. Each states its rules in everyday words, no lists or field names |
| Skills | Bundle; couples/households both ways, last year and requests one way, one loop vs any pairing, exhaustive search for Impossible | Unchanged (SKILL.md not in the diff) |
| Verifier | Computed by santa.py from PEOPLE/EXCLUDED in each verifier; any valid draw accepted | Same scheme for 006-010; I checked every EXCLUDED list against its prompt and they match. 007 and 008 add aliases ("Uncle Ray", "Grandpa Walt"...). No rule beyond the skill: a departed member (010) is simply left out of PEOPLE, so a draw naming Felix fails as "not in the group" |
| Use cases | 001-005 | 001-010, each a different trap, checked by brute force over all permutations: 006 one loop exists (12) only if last year is read one way, read both ways none exists; 007 Impossible because Ray and June can each receive only from Ana (004's cause was three givers for two receivers); 008 ten people, two households, 6494 valid loops; 009 any pairing, only 2 valid draws, both with a mutual pair, so wrongly demanding one loop gives Impossible; 010 Felix out but in last year's draws, 44 valid loops. Weakest: 008, where reading last year both ways still leaves draws, so it mainly tests applying 27 exclusions |
| Difficulty | Medium | Medium; Impossible is now the answer in 3 of 10 (003, 004, 007) |

- Open points from the staff review: none were open. The corner-case note "the only alias is Grandma Rosa in case 001" is now out of date: verifier_007.py:11 and verifier_008.py:11 add aliases for "Uncle Ray"/"Aunt June" and "Grandpa Walt"/"Grandma Bev".
- New problems: none. `./run.sh check task=secret-santa-matcher` fails only on the expected "use-cases/ must hold exactly 001.json ... 005.json".
- **Suggested decision: done** — the five new cases match their prompts, are computed by the existing solver, and each tests a different rule from the skill.
