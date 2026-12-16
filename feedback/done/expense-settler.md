# [ ] expense-settler

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, shared expenses

Difficulty: Hard
  - Reason: Working out each person's balance to the cent (uneven shares, refunds, someone treating others) is careful bookkeeping, and the fewest payments needs a search for the most groups whose balances cancel out; the usual shortcut, the biggest debtor paying the biggest creditor, often gives one payment too many and is rejected

Skill summary: After a trip or a month of shared bills, where different people paid for different things, it works out who should pay whom so everyone is even, with as few payments as possible; for example, instead of six transfers it finds that three are enough

Background (non-technical general description): When friends or colleagues share costs on a trip or in a household, one person often pays up front and the group later settles who owes whom. Expense-splitting apps do this, and a good settlement leaves everyone even with as few payments as possible

## [ ] Task prompt

- Example: We're back from the beach trip and everyone logged what they paid in our shared sheet, which I exported and attached. Who needs to pay whom so we're all square? We'd like as few transfers as possible, nobody wants six Venmo requests.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any group sharing costs can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any group's expenses
- Reasonable: Yes
  - Reason: Groups settle trips, houses and clubs and want few transfers
- Why this specific skill: It fixes the usual conventions (who gets a leftover cent, how a refund is shared, a name with x2 takes two shares) and warns that the common shortcut does not always give the fewest payments
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the payments settle every balance to 0 with the fewest payments, as the prompt asks. The balances and the minimum are computed from the case's sheet by checks.py and settle.py, not pasted. Any such set of payments is accepted, as the skill says. The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; the balances must be exactly 0 in cents and the number of payments must equal the minimum
- Corner cases: A name with a space would not match the \S+ in settle.py LINE, but every name in the cases is one word. An amount like 12.5 or none written as None is rejected, as the skill says two decimals and none

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #53 (Easy-Bob, zs56): Tasks: use cases 006-010 for four tasks and the new transit-fare-check task (zs56)
- Merged: yes
- What changed: added use cases 006-010 (an already even roommate sheet where someone claims a few cents, fewest-payments traps, a camping trip described in words with a refund (008), a lake house shared by two families and a friend, leftover cents; files and verifier_006.py-010.py). Skill, cases 001-005 and the solver unchanged.
- Review points it touches:
  - Difficulty (hard): PR's Codex pilot 9/10 right, 5.7 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: PR #53 only adds cases 006-010; SKILL.md, 001-005, settle.py and checks.py are unchanged (`git diff 5e473e8e4 HEAD -- tasks/expense-settler` touches only the new files). |
| Task prompt | Natural | Natural: "Cabin weekend expenses are in the attached sheet. Can you work out who owes whom? As few transfers as possible please, half of us only met that weekend..." (007). 008 tells a camping trip in words like 005; 010 says "the Brennans" while the sheet uses `Brennan x2`, as a real family sheet would. |
| Skills | Bundle: whole cents, leftover cents in listed order, refunds, `xN` shares, most zero-sum groups | Unchanged; the new cases use only rules it states (refunds 009, `x2`/`x3` shares 008-010, treats 008). |
| Verifier | Balances and minimum computed by checks.py/settle.py from the sheet; any fewest settling set accepted | Same code: 006/007/009/010 read their own expenses.csv via `sheet()`; 008 types the five expenses from the prompt (`verifier_008.py:7`), matching it (no leftover cents, so the unstated sharer order does not matter). No rule beyond the skill. |
| Use cases | 001-005 | 001-010. Computed: 006 already even (none), 007 min 4 vs biggest-to-biggest 5, 008 min 3, 009 min 5 (one creditor), 010 min 2 (one creditor). Realistic sheets, no template. Only 007 adds a fewest-payments trap; 009 and 010 test balances (refunds, weights) with a trivial settlement. 006 is weak (see below). |
| Difficulty | Hard | Medium-hard now: the PR's Codex pilot was 9/10 right, 5.7 mean tool calls; 3 of the 5 new cases have a single creditor or no payments, so the hard part (most zero-sum groups) is tested only by 001, 004 and 007. |

- Open points from the staff review: names with a space would not match `\S+` in `LINE` (`tasks/expense-settler/verifiers/settle.py:14`): still open but harmless, every name in 006-010 is one word.
- New problems: case 006 is degenerate: each 100.00 bill is paid by the first-listed sharer and the three rotate, so any consistent leftover-cent rule (first listed, last listed, to the payer, dropped) leaves everyone at 0; the answer `none` is reached without applying the skill's rule, and only an invented debt fails. Otherwise none; `./run.sh check task=expense-settler` reports only the expected 001-005 count line, and all ten verifiers load and their `plan()` matches `minimum()`.
- **Suggested decision: done** — The new cases are natural, computed by the same deterministic code from their own files, and 007 adds a real fewest-payments trap; 006 could be made to depend on the leftover-cent order (e.g. a bill whose payer is not listed first).
