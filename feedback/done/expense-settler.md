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
