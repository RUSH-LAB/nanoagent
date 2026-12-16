# [ ] thrift-markdown

**Decision: Revise. The need is real (a charity shop volunteer pricing the floor by the shop's markdown rules), but every prompt attaches an export from the shop's till, and a till that knows each tag date would already ring up the price; the volunteer should type or photograph the items on the rail, or attach the shop's own donation sheet, and the price rules stay in the skill**

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, charity retail pricing

Difficulty: Easy
  - Reason: Work out each item's age from its tag date, take the bigger of the age and colour discounts, round half a cent up and apply the 0.50 minimum; the traps are the band edges (exactly 14, 28 and 42 days), not adding the two discounts, and a tag price already under 0.50, which keeps its price

Skill summary: A volunteer at a charity second-hand shop asks what each item on the shelves sells for today and which old items to take off; items get cheaper the longer they sit (25% off after 2 weeks, 50% after 4, taken off after 6) and this week's tag colour is half off, taking the bigger discount, never both, and nothing under $0.50; for example, with blue as the colour of the week, an $18 blue denim jacket tagged 20 days ago sells for $9.00 (half off, not 25% plus 50%) and a 75-cent blue paperback sells for $0.50

Background (non-technical general description): A charity thrift shop sells donated goods and commonly lowers the price of items the longer they sit unsold, often with a weekly coloured tag that gets an extra discount. Shop volunteers must work out each item's current price and which old items to take off the shop floor. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Morning! This week's half-off tag is blue. Can you tell me what everything on the floor rings up at today, and what needs pulling? The tagged items export from the till is attached.
- Natural or too structured: Too structured
  - Reason: Every prompt attaches the till's export of tagged items, which no volunteer has: a till that knew the tag dates would already price the items

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill follows one charity shop's own markdown schedule, colour of the week and 0.50 minimum, and its till export columns
    - Why bundle: Any volunteer at the shop can use it, and it can work together with other shop skills
- Unique and specific to the task prompt: No
  - Reason: It works for any day and any colour of the week with any tagged-items export
- Reasonable: Yes
  - Reason: Volunteers need to price the floor and pull old items every day
- Why this specific skill: The prices depend on the shop's own age bands, the larger-discount-only rule and the minimum price
- Could other common skills do it: No
  - Reason: The markdown rules are not attached anywhere else and the run has no internet access, so they exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the price or pull of each item as the prompt asks. The expected lines are computed by shop.price_lines from the case's CSV with the run's date, using whole cent arithmetic; the RULES table in shop.py:21 is copied from the skill. Line format is stated in the skill
- Too vague, what it would miss: Not too vague; every item line is compared exactly, in the export's order, and extra lines are rejected
- Corner cases: None found; the age edges 14, 28 and 42 and tag prices under 0.50 appear in the cases and the half-up rounding is done on integers. Two spaces inside a line are not tolerated, which the skill's format already rules out

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #58 (chloep23, NetID not given in the PR; Chloe Park): Chloe Park: added library-fines task and cases 006–010 for four existing tasks
- Merged: yes
- What changed: added use cases 006-010 (colour-of-the-week markdowns: purple with maybe no purple tags out, yellow on the book table with small prices, white half off on the seasonal rail, and two more; each attaches tagged_items.csv; verifier_006.py-010.py). Skill, cases 001-005 and the solver unchanged.
- Review points it touches:
  - Decision (revise: every prompt attaches a till export that would already know the price; the items should be typed or photographed, or the shop's donation sheet attached): not addressed; the new cases also attach tagged_items.csv.
  - Difficulty: PR's Codex pilot 4.0 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Revise: every prompt attaches the till's tagged-items export, and a till that knows each tag date would already ring up the price | Still holds: PR #58 adds cases 006-010 only, and each attaches the same kind of tagged_items.csv; skill, solver and 001-005 unchanged (`git diff 5e473e8e4 HEAD` touches only the new files) |
| Task prompt | Too structured: "...The tagged items export from the till is attached." | Same problem: 009 "furniture corner needs repricing before we open. red tags are half price this week. attached is the export, prices for today and anything to pull please". The wording is casual, but every new prompt still hands over a till export (006 "the attached export", 007 "The full export from the till", 010 "The seasonal rail's export") |
| Skills | price-the-floor: age bands, colour of the week, larger discount only, half-up rounding, 0.50 minimum, answer block format | Unchanged (no diff in skill/ since 5e473e8e4); it still opens with "gives you ... the till's tagged-items export" (SKILL.md:8) |
| Verifier | Expected lines from shop.price_lines on the case's CSV with the run's date, whole-cent arithmetic; exact line-by-line compare | Same: verifier_006-010.py call `price_lines("<case>", today, "<colour>")` with the colour each prompt names (purple, green, yellow, red, white); RULES in shop.py:18-19 matches SKILL.md. Every rule the new cases depend on is stated in the skill |
| Use cases | 001-005 | 001-010. Expected answers recomputed with the solver: 008 is the strongest (small prices: 0.45 yellow keeps 0.45, 0.80 yellow → 0.50 minimum, 0.60 at 25% → 0.50); 009 has half-up rounding (39.95/2 → 19.98, 13.33/2 → 6.67); 010 has white items pulled at 42 and 46 days despite the colour, and a 0.45 item pulled at 50 days; 007 runs every band edge (13, 14, 27, 28, 41, 42), which 001 already covers. Weak: 006 has no purple item at all, so the colour of the week changes no answer and it is only age markdowns plus rounding. Data is invented but plausible; the five follow one template (one CSV, one colour, same columns) |
| Difficulty | Easy | Easy: one script prices every case; the new cases add no new kind of work |

- Open points from the staff review: The till export that would already know the price (Decision, Task prompt): still open, the new cases repeat it (use-cases/006-010.json each list `tagged_items.csv`). Skill "Unique and specific: No": unchanged, the skill is unchanged. Verifier corner cases: none found then, none now.
- New problems: 006 is degenerate for the colour rule: no item is purple (use-cases/files/006/tagged_items.csv), so getting "never both" or the colour wrong cannot change its answer. `./run.sh check task=thrift-markdown` fails only on "use-cases/ must hold exactly 001.json ... 005.json", as expected for a 10-case task.
- **Suggested decision: revise-needed** — The PR adds cases but does not touch the reason for revision: every prompt still attaches a till export with each tag date; the items should be typed or photographed from the rail, or the shop's own donation sheet attached. Case 006 should also get at least one purple item.
