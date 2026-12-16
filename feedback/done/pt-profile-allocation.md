# [ ] pt-profile-allocation

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, portfolio allocation

Difficulty: Easy
  - Reason: Fill the best scores first up to each limit; the traps are an industry that is already full (skip to the next stock in another industry), stocks scored 0 or below that must not be bought, and cash ending above the minimum when the limits stop the fill early

Skill summary: An investor or adviser has a list of stocks, each scored by their stock-picking model, and the client's limits (such as at most 20% in one stock, at most 40% in one industry and at least 10% in cash); it decides how much of the portfolio to put in each stock so the best-scored stocks get as much as the limits allow, fills the best scores first, skips stocks scored 0 or below, and keeps the rest in cash

Background (non-technical general description): Investors often have a risk profile that caps how much may go into one stock or one sector and requires a minimum cash reserve. Portfolio managers who rank stocks with a scoring model must turn those scores into actual portfolio weights that respect such caps. The rules are summarized in the skill.

## [ ] Task prompt

- Example: This week's screen from my scoring model is attached. My own account runs on what I call the moderate profile: no one stock gets past a fifth of the portfolio, no sector goes over 40%, and I always keep at least a tenth in cash. Within that, what allocation gets the highest total score?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any adviser or investor with a scored screen and limits can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any screen and any set of limits
- Reasonable: Yes
  - Reason: Advisers really turn a model's scores into weights that obey the client's policy
- Why this specific skill: It fills the best scores first under three nested caps and keeps the leftover as cash
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for, an allocation with the highest total score; the optimum is computed by rules.py from the screen and limits, and it accepts any allocation that meets every cap and reaches that score, which suits ties; the TICKER: N% and Cash lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks every cap, the sum of 100% and the total score against the optimum with a 1e-6 tolerance, so a partial fill or a held negative score fails
- Corner cases: Ties between equal scores are accepted in any split, which is right. A line such as "XYZ: 0%" is rejected although harmless, and weights rounded to a few decimals could break a cap or the optimum by more than 1e-6; the five cases use round limits so this does not show. Matching of tickers is case-sensitive

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches screen.csv; position, sector and cash limits are typed into the verifier from the prompt (006 22.5/37.5/12, 007 30/40/25 with two tied energy stocks, 008 banks only 18/45/8, 009 signed scores 15/30/10, 010 a 63% cash minimum 16/25)
- Review points it touches: Verifier, Corner cases: 007 has tied scores (accepted in any split, as the review says); 006 uses non-round limits (22.5%, 37.5%), the review notes rounded weights could break a cap or the optimum by more than 1e-6 with non-round limits. Task prompt: five more prompts
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (Easy, portfolio allocation; natural prompts, optimum computed by rules.py) | Still holds: PR #89 adds cases 006-010 only; skill, rules.py, allocation.py and 001-005 are unchanged (`git diff 5e473e8e4 HEAD` shows only added files) |
| Task prompt | Natural: "This week's screen from my scoring model is attached. My own account runs on what I call the moderate profile..." | Natural but terser and less situated than 001-005: 010 "A large withdrawal is coming, so the cash minimum is 63%. Can you optimize the remainder..." gives a reason; 007 ("Two energy stocks came out tied") and 009 ("Our revised model uses signed scores") announce their trap in the prompt |
| Skills | allocate-by-score: fill best scores first under position cap, sector cap, cash floor; skip scores <= 0; ties in any order | Unchanged (no diff in skill/ since 5e473e8e4) |
| Verifier | Checks every cap, sum 100% and total score against rules.best's optimum, 1e-6 tolerance | Same: verifier_006-010.py call `read_case("<case>", ...)` on the case's own screen.csv with the limits from the prompt (e.g. verifier_006.py:3 `position=22.5, sector=37.5, cash=12`, matching 006.json). Every rule the new cases need is stated in the skill |
| Use cases | 001-005 | 001-010. Expected (from the solver): 006 non-round caps, Tech full after AMD 22.5% + MSFT 15% so ACN gets 0, KO 13%; 007 XOM/CVX tied at 0.92, Energy full at 40% so COP 0, cash 25%; 008 one sector (Banks), sector cap 45% binds, cash 55%; 009 scores 0 (T, DE) not held, WMT 0.01 held, cash 70%; 010 63% floor, Health full after UNH 16% + LLY 9%, three-way tie at 81 for the last 12%. 009 is close to 004 (negative scores, cash well above floor); 007 and 010 both rest on ties. Scores are model outputs, so invented values are realistic enough |
| Difficulty | Easy | Easy: the same greedy fill solves all ten; the new cases add no new kind of work |

- Open points from the staff review: Ties accepted in any split: confirmed by 007 and 010, where verdict compares only the total score (allocation.py:56-58). Rounded weights vs 1e-6 tolerance with non-round limits: 006 (22.5/37.5/12) has exact answers at one decimal (AMD 22.5, MSFT 15, KO 13), so it does not trigger it; still open in principle. "XYZ: 0%" rejected (allocation.py:41): still open, harmless since the skill says to leave out stocks with no weight. Case-sensitive tickers: unchanged.
- New problems: none. `./run.sh check task=pt-profile-allocation` fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); every verifier_001-010 imports and computes EXPECTED.
- **Suggested decision: done** — The PR adds five code-verified cases on the unchanged skill and verifier; 009 overlaps 004 and two prompts name their trap, but nothing in the staff review is invalidated.
