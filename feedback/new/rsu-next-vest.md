# [ ] rsu-next-vest

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:


## Updates from student PRs

### PR #73 (hosung-k1m, hk63): hk63 - add rsu-next-vest and cases 006-010 for dinner-plan-verifier, minesweeper-verifier, pogo-calculate-verifier, tetris-verifier
- Merged: yes (on the merged branch the 10-case check passes for all ten cases)
- What changed: new task. Skill next-vest-value (which RSUs vest at the next vest date after today, from grant notices or an equity portal export, and the units, units withheld for sell-to-cover, net units, and gross and net value at a given share price); env/; 10 cases, all with relative dates (rendered for the run's date; the check runs each on 366 dates): an awards export, a summary with a new hire grant and refreshers, a welcome RSU email, a last day before the next vest, two award notices whose hire grant's last vest releases the rounding remainder, a grant at its six-month cliff, a refresher in both the export and its notice (counted once), a last day on the vest date, 10/20/30/40 back-weighted shares and a grant still pending acceptance, a person who does not sell to cover; solver verifiers/vesting.py.
- Review points it touches: every field is empty (new task).
- Your update:
