# [ ] dinner-plan-verifier

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, home cooking

Difficulty: Hard
  - Reason: The agent turns a recipe description into steps, then has to fit them around one cook, a few burners and the oven, including oven heating time, with every dish ready inside its own window; finding the latest start means trying many orders, and some dinners are not possible at all

Skill summary: A home cook says what they are making for dinner (each dish's steps and how long they take), when they want to eat, and what their kitchen has; it works out the latest time they can start so every dish is ready on time, keeping in mind that the cook can only do one hands-on thing at a time, each burner and oven holds one dish, and the oven needs time to heat up, or says the dinner cannot be done in time

Background (non-technical general description): Cooking several dishes for a set dinner time is a juggling act: some steps need the cook's hands (chopping, stirring), others run by themselves (roasting, simmering), there are only so many burners and one oven, the oven has to heat up first, and some dishes must be served right away while others can wait. Home cooks often work backward from dinner time to decide when to start, and sometimes find it cannot all fit

## [ ] Task prompt

- Example: We're having people over for a roast chicken dinner at 6:30 on Sunday. The chicken needs 15 minutes of prep, then roasts for 70 minutes at 425°F, then rests 10 to 30 minutes before carving. Mashed potatoes are 15 minutes of peeling, 20 minutes boiling on the stove (I don't have to watch them), then 5 minutes of mashing, and they can sit up to 15 minutes. The gravy is 10 minutes of stirring on a burner and has to be done no more than 5 minutes before we eat. My oven takes 17 minutes to heat up to 425 from cold. I have two burners and I'm home all afternoon from 2. What's the latest I can start?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any home cook can use it, and it can work together with recipe or shopping skills
- Unique and specific to the task prompt: No
  - Reason: It works for any dinner with steps, windows and a kitchen
- Reasonable: Yes
  - Reason: Cooks do ask when they must start so every dish is ready together
- Why this specific skill: The skill fixes the scheduling model: one cook, one dish per burner or oven, ovens start cold and heating counts as the start
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the latest start the prompt asks for. The expected start is computed by an exact search over all step orders and equipment choices (schedule.optimal_start), from the dinner typed into each verifier from its prompt, not a pasted answer. The Start line and not possible are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the start to the minute, so a plan that starts a few minutes early or one that wrongly says not possible is rejected
- Corner cases: Use case 003 (two ovens) gives a 400 to 450 oven change time of 7 minutes in the verifier that the prompt does not state; checked by making it far longer, the answer stays 18:15, so it does not matter. The line is compared after whitespace collapse, so only the form Start: HH:MM counts

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #73 (hosung-k1m, hk63): hk63 - add rsu-next-vest and cases 006-010 for dinner-plan-verifier, minesweeper-verifier, pogo-calculate-verifier, tetris-verifier
- Merged: yes (on the merged branch the 10-case check passes for all ten cases)
- What changed: cases 006-010 added (prompt-only, verifier_006-010.py with the shared solver): 006 sleepover pizzas, two on one baking stone in one oven; 007 chili and bread with rising time, start any time after noon; 008 baked mac and cheese, home at 4:15; 009 Sunday roast potatoes and cod with a hold of up to half an hour (no plan fits: Start: not possible); 010 date night with panna cotta that needs 4 hours in the fridge. Skill, env and cases 001-005 unchanged.
- Review points it touches: Task prompt: five more prompts. Difficulty: the new cases add one oven slot shared by two dishes (006), long passive steps (007, 010) and an impossible plan (009).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Done (header unticked; all three sections reviewed) | Still holds: PR #73 only added cases 006-010 and their verifiers; skill, env, dinner.py, schedule.py and 001-005 are unchanged (`git diff 5e473e8e4 HEAD` shows only the 10 new files) |
| Task prompt | Natural (roast chicken dinner at 6:30) | Natural: "Pizza night for my daughter's sleepover, and the girls want to eat at 6:30. The dough is already made..." (006); 008 is lower-case and terse like 004 ("baked mac and cheese for my son's birthday, dinner at 6..."), so the styles vary |
| Skills | plan-dinner: one cook, one dish per oven/burner, cold ovens, heating counts as the start | Unchanged |
| Verifier | Exact search (schedule.optimal_start) over the dinner typed from each prompt; Start line compared | Same: each new verifier types the prompt's dinner into `dinner(...)` and the answer is computed (006 17:25, 007 16:25, 008 17:13, 009 not possible, 010 15:26). No new rule outside the skill; 009's "about 20 minutes whichever way" matches dinner.py adding each change both ways; 007's chili has no stated window, so it ends exactly at serving, which the skill states |
| Use cases | 001-005 | 001-010, each different in substance: 006 two dishes queued on one oven with a 45-minute preheat as the binding step; 007 long passive rises plus a 150-minute simmer that collides with kneading for the cook's hands; 008 two burner steps feeding one bake; 009 impossible because one oven cannot go 450 → 350 in time (unlike 002, which is impossible for lack of time after getting home); 010 a 4-hour fridge step sets the start. Realistic times; no weak case |
| Difficulty | Hard | Still Hard: 007 and 010 need the cook conflict between overlapping chains, and 009 needs the temperature change counted to see it is impossible |

- Open points from the staff review: 003's unstated 400↔450 change time (7 minutes) is unchanged (`tasks/dinner-plan-verifier/verifiers/verifier_003.py:16`) and still does not matter (answer 18:15 per the staff check). No other open points were raised.
- New problems: none. 009's "from 3" start time does not matter, because the oven order alone makes it impossible; that is fine for a not-possible case. `./run.sh check task=dinner-plan-verifier` stops only at the 5-case rule (expected for 10 cases).
- **Suggested decision: done** — The new cases are distinct, natural and computed by the same exact solver from each prompt's own numbers, so the done decision still holds.
