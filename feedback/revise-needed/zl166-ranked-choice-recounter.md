# [ ] zl166-ranked-choice-recounter

**Decision: Revise. A real need (a club, a student council or a co-op board counting its own ranked-choice vote), but in 3 of the 5 cases (001, 003, 004) the winner is decided by an invented tie rule (the name last in A to Z order is dropped), not by the votes: with the opposite order the winner changes; most cases should be decided by the votes, and where a tie decides, the group should state its own tie rule (such as drawing lots) or the agent should report the tie**

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, elections

Difficulty: TBA
  - Reason: TBA

Skill summary: A small group (a garden club, a student council, a co-op board) held a vote where each person ranks the options in order instead of picking one; it counts the ballots: if no option is first on more than half of them, the option with the fewest first choices is dropped and each of its ballots goes to that voter's next choice still in the race, repeating until one option has more than half, and it reports the winner and the order options were dropped; for example, a garden club choosing a tree starts at oak 3, pine 3, maple 2, willow 1, so willow is dropped and its voter's next choice, maple, gets the vote, leaving oak, pine and maple tied at 3

Background (non-technical general description): Ranked-choice voting, also called instant-runoff voting, lets voters rank candidates in order of preference, and it is used in some elections around the world. If no candidate has a majority, the weakest candidate is dropped and their votes pass to the voters' next choices, repeating until someone wins. Election officials or observers may recount an election this way. The rules are summarized in the skill.

## [ ] Task prompt

- Example: We just ran our garden club's vote for which tree to plant by the entrance, ranked choice. Options were maple, oak, pine and willow. Nine members voted:

  1. oak, pine
  2. oak, maple
  3. oak
  4. pine, maple
  5. pine, oak
  6. maple, pine
  7. maple, willow, pine
  8. willow, maple
  9. pine, willow

  Could you do the instant-runoff count and tell me which tree won and who got knocked out along the way?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It uses one tie rule, that the tied candidate last in A to Z is eliminated, and its own answer format
    - Why bundle: Anyone who runs a ranked-choice vote can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any ranked-choice election, not just this prompt
- Reasonable: Yes
  - Reason: Clubs, councils and co-ops run ranked-choice votes and need a recount
- Why this specific skill: A tie for fewest votes needs one fixed rule, and case 003 depends on it
- Could other common skills do it: No
  - Reason: Instant runoff is well known, but the tie rule exists only in the skill, so another skill could eliminate a different candidate and give a different order

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the elimination order and the winner. The expected answer is computed by recount() in rcv.py from the ballots in the prompt or the attached ballots.csv, with a strict majority of the ballots still counting and the last name out on a tie. The two lines are in the skill's Output format. It ignores case, which the skill does not mention
- Too vague, what it would miss: Not too vague; the whole elimination order and the winner are compared, so a right winner with a wrong order is rejected
- Corner cases: Case 003 has a tie for fewest (Mateo and Tobias), and the code eliminates Tobias. Case 002 is won in the first round, so Eliminated must be none

Feedback from human on verifiers:

TBA
