---
name: check-claims
description: Fact-check one-sentence claims about a basketball game against its box score, labelling each supported, contradicted or not found, with the number the box score gives.
---

# Check claims against a box score

The box score gives one line per player: team, minutes, points, rebounds and assists. The two teams, which one was at home and the final score come with it (in the file, or in the message when the file has only the players).

## Reading a claim

Each claim names one subject (a player, spelled as in the box score, or a team, "The <team>"), one stat (points, rebounds, assists or minutes, named in the claim) and one comparison with a number N, in the words a writer uses:

- at least N: "at least N", "N or more", "N-plus"
- more than N: "more than N", "over N", "topped N"
- exactly N: the number alone ("scored 31 points", "grabbed 11 rebounds", "logged 30 minutes") or "exactly N"
- at most N: "at most N", "no more than N", "N or fewer", "held to N or fewer"
- fewer than N: "fewer than N", "under N", "held under N"

The verb (scored, poured in, put up, added; grabbed, pulled down; handed out, dished out, had; played, logged) never changes the comparison.

So a stat equal to N satisfies at least, exactly and at most, and fails more than and fewer than.

## Looking up the number

- A player's number is that stat on the player's line.
- A team's number is only its final score, for a points claim. The box score gives no other team stat: never add up the players' rebounds, assists or minutes for a team.
- There is no number when the player has no line in this game, when the team did not play in it, or when the claim asks for a team's rebounds, assists or minutes.

## Labels

- **supported**: the number satisfies the comparison;
- **contradicted**: it does not;
- **not found**: there is no number.

## Output format

End your reply with `<answer>`, then one line per claim in the order given, numbered as the claims are (1, 2, ...), then `</answer>`, each on a line of its own. Each line is `Claim `, the number, `: `, the label, and, unless the label is `not found`, a space and the number looked up in parentheses (whether the claim holds or not):

```
<answer>
Claim 1: supported (31)
Claim 2: contradicted (31)
Claim 3: not found
</answer>
```
