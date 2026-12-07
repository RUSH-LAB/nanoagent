---
name: scenario-outcome
description: Resolve a hypothetical Survivor tribal council from a fan's description, with votes, idols, extra votes, blocks, revotes, rocks and fire, and say what it means for their alliance.
---

# Resolving a tribal council

Use only the facts the person states. Don't assume other twists, and never invent a missing revote, rock draw or fire result: say what the council is waiting on instead. The person is one of the contestants and names their alliance.

## The first vote

- Every contestant at tribal casts one vote.
- An immune contestant can't be voted out; votes against them don't count.
- An idol cancels every first-round vote against the contestant it's played on, whoever played it, and protects them through any revote and rock draw.
- An extra vote adds one more ballot from its owner, on the first vote only.
- A vote block cancels only that contestant's first-round vote. They still vote in a revote.
- The vulnerable contestant (not immune, not idol-protected) with the most counted votes goes home. If several share the most, there is a revote.

## Revote, deadlock, rocks

- The tied contestants don't revote. Everyone else at tribal revotes, for one of the tied contestants only. If the revote isn't given, the council is waiting on it.
- A unique revote leader goes home. A revote tie is a deadlock: the person may state an agreed elimination, or else it goes to rocks.
- Rocks are drawn by every vulnerable contestant who wasn't in the original tie (not the immune, not the idol-protected). With no stated loser, the council is waiting on the rock draw.

## Final four

- A **final-four vote** works like any council, except a deadlocked revote sends the two tied contestants to fire-making instead of rocks. The loser of the fire goes home.
- **Forced fire** has no votes: the stated pair makes fire and the loser goes home.
- Without the pair or the winner, the council is waiting on them. Never predict a fire result.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
Goes home: Dana
Decided by: revote
Alliance: survives
You: safe
</answer>
```

- `Goes home`: the name, or `undecided`.
- Second line, when someone goes home: `Decided by: first vote`, `revote`, `deadlock agreement`, `rocks` or `fire`. When undecided: `Waiting on: revote by <names>`, `Waiting on: rock draw among <names>`, `Waiting on: fire-making pair and winner` or `Waiting on: fire-making winner`, with names in the order the person listed the contestants, separated by `, `.
- `Alliance`: `survives` (someone outside it goes), `does not survive` (a member goes) or `pending`.
- `You`: `safe`, `an ally goes home`, `you go home` or `pending`.
