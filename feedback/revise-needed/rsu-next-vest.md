# [ ] rsu-next-vest

**Decision: Revise. A real everyday question with real vesting rules and ten distinct cases, but the equity exports are invented: a generic CSV under different file names, not any real portal's format. Rebuild each case's files in the actual export format of a real equity portal (for example Schwab Equity Award Center, E*Trade/Morgan Stanley at Work, Fidelity NetBenefits, Shareworks, Carta), varied across cases as people use different brokers, with the verifier reading those real columns.**

Author: hosung-k1m (hk63)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, personal finance (equity compensation)

Difficulty: Medium
  - Reason: One short exact-fraction script once the grants are read, but each case hides a rule the obvious answer skips: vest start date instead of grant date, the cliff releasing a lump, back-weighted yearly shares, floor-of-cumulative rounding (the last vest releases the remainder, e.g. case 006's 63 units where 1,000/16 is 62.5), per-grant round-up of withholding, options/ESPP/cancelled grants left out, a grant counted once across export and notice, and a last day that cuts off vests

Skill summary: From someone's equity portal export or RSU award notices, it finds which grants vest at the next vest date and works out the units, the units sold to cover taxes, the net units and their gross and net value at the share price the person gives

Background (non-technical general description): Many tech employees are paid partly in restricted stock units (RSUs), company shares that become theirs bit by bit on a schedule, often with a one-year "cliff" before anything arrives. People often hold several grants (a hire grant and yearly refreshers) on different schedules, and when shares vest the company usually sells part of them to pay the taxes. So the question "what will my next vest actually put in my account?" takes some work: find which grants vest next, count the shares, take out the taxes and multiply by the stock price. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Pulled my equity awards export off the stock portal, it's in the folder. Stock's trading at $63.18 right now and they sell 22% of every vest to cover taxes. How much am I actually going to walk away with from my next vest, shares and dollars?
- Natural or too structured: Natural
  - Reason: Each prompt is a person's own situation in casual words (an apartment deposit, a kitchen remodel, leaving the job), with the price and withholding they would know and the file they would download; no rule from the skill is restated

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with RSUs can use it, and it fits with other personal-finance skills (taxes, budgeting)
- Unique and specific to the task prompt: No
  - Reason: It works for any RSU holder's export or award notices, not only these cases
- Reasonable: Yes
  - Reason: The rules match how equity plans vest (vest start date, cliff, monthly/quarterly vests on the start date's day, cumulative whole-share rounding, sell-to-cover); the price is given, not looked up, so the answer does not change over time
- Why this specific skill: It turns a portal export or award email into the exact shares and dollars of the next vest, which equity portals show only one grant at a time
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/vesting.py reads the case's own starting files (CSV export and .txt notices, rendered for the run's date), applies the skill's rules with exact fractions and Decimal half-up cents, and compares every answer line; each verifier passes only the price, withholding and last day stated in its prompt. Every rule it applies is in the skill
- Too vague, what it would miss: Not too vague; it checks each vesting grant's units, the totals, withheld units and both values to the cent
- Corner cases: Grant lines are accepted in any order, though the skill asks for text order (more lenient, not wrong). The notice reader needs the exact labels ("Award Number:", "Vesting Commencement Date:") that all three notices use, and every CSV has the same column headers; fine for the shipped cases but a narrow reader. Otherwise none found

Feedback from human on verifiers:


## Updates from student PRs

### PR #73 (hosung-k1m, hk63): hk63 - add rsu-next-vest and cases 006-010 for dinner-plan-verifier, minesweeper-verifier, pogo-calculate-verifier, tetris-verifier
- Merged: yes (on the merged branch the 10-case check passes for all ten cases)
- What changed: new task. Skill next-vest-value (which RSUs vest at the next vest date after today, from grant notices or an equity portal export, and the units, units withheld for sell-to-cover, net units, and gross and net value at a given share price); env/; 10 cases, all with relative dates (rendered for the run's date; the check runs each on 366 dates): an awards export, a summary with a new hire grant and refreshers, a welcome RSU email, a last day before the next vest, two award notices whose hire grant's last vest releases the rounding remainder, a grant at its six-month cliff, a refresher in both the export and its notice (counted once), a last day on the vest date, 10/20/30/40 back-weighted shares and a grant still pending acceptance, a person who does not sell to cover; solver verifiers/vesting.py.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 differ in substance, each built around another rule: 001 one grant monthly after its cliff; 002 hire grant, refreshers, an NSO and a cancelled grant; 003 a first vest at the cliff from an award email; 004 5/15/40/40 semiannual; 005 a last day before the next vest (nothing vests); 006 two notices, the hire grant's last vest (63 units, the rounding remainder) with an annual refresher the same day; 007 an annual grant and a 6-month-cliff grant, an ISO left out; 008 a refresher in both the export and its notice, counted once; 009 last day on the vest date, one grant at its cliff; 010 10/20/30/40 quarterly, a pending-acceptance grant that counts, a forfeited grant and an NSO left out, no withholding. Dates are relative, so the answers stay fixed. Each prompt is its own person; the data is realistic (company-like award emails, odd unit counts). Weak spot: all eight CSVs share the same column headers and all three notices the same labels, so the file formats look like one portal rather than several; not a template of the prompts.
- New problems: none. EXPECTED computes for all of 006-010 today (e.g. 006: BWA-0912 63, BWA-2240 450, net value 3944.95). `./run.sh check task=rsu-next-vest` stops only at the 5-case layout rule, as expected for a 10-case task; the PR says the 10-case check passes for all ten.
- **Suggested decision: done** — move from new to done: natural prompts, real-shaped data, a general skill stating every rule the verifier checks, and ten distinct cases.
