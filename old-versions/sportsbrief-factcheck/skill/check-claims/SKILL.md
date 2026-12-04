---
name: check-claims
description: Fact-check one-sentence claims about a basketball game against its box score, labelling each supported, contradicted or not found, with the number the box score gives.
---

# Check claims against a box score

The box score gives the two teams, which one was at home, the final score and one line per player: team, minutes, points, rebounds and assists.

## Reading a claim

Each claim names one subject (a player, spelled as in the box score, or a team, "The <team>"), one stat (points, rebounds, assists or minutes) and one comparison with a number N:

- "at least N": N or more
- "more than N": greater than N
- "exactly N": equal to N
- "at most N": N or less
- "fewer than N": less than N

So a stat equal to N satisfies at least, exactly and at most, and fails more than and fewer than.

## Looking up the number

- A player's number is that stat on the player's line.
- A team's number is only its final score, for a points claim. The box score gives no other team stat: never add up the players' rebounds, assists or minutes for a team.
- There is no number when the player has no line in this game, when the team did not play in it, or when the claim asks for a team's rebounds, assists or minutes.

## Labels

- **supported**: the number satisfies the comparison;
- **contradicted**: it does not;
- **not found**: there is no number.

## The reply

End the reply with one line per claim, in the order given, numbered as the claims are (1, 2, ...): the label, and the number looked up in brackets (whether the claim holds or not; none for not found).

```
Claim 1: supported (31)
Claim 2: contradicted (31)
Claim 3: not found
```
