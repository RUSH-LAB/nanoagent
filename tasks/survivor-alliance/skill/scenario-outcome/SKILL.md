---
name: scenario-outcome
description: 'Resolves ordinary Survivor tribal councils: counts votes, idols, extra votes and blocks, then computes revotes, deadlocks, rocks or fire. Use when asked who goes home or alliance fate.'
---

# Scenario outcome

## What to do
Work from the user's plain-English description and resolve the tribal council using only stated facts. Determine who is eliminated, whether the user's alliance survives, and what happens to the user's named alliance member, if one was named. If the facts do not produce one elimination, report the precise unresolved point and the missing facts. Never ask for JSON, structured input, or an ordered roster; ask only about an ambiguous final-four format.

## Standard format
- Ordinary tribal councils use the standard vote/revote/deadlock/rocks format.
- A four-person tribe is not automatically the final four.

## Initial votes and stated protections
- Each attending contestant casts one ordinary initial ballot.
- A stated challenge-immune contestant is protected throughout the tribal council and cannot be voted out; ballots cast against that contestant do not count.
- An idol nullifies every initial ballot cast against its target, no matter who played it. Idol protection lasts through any revote and through deadlock/rocks.
- An extra vote adds one additional ballot from its owner to the stated target, only on the initial vote.
- A vote block removes only that contestant's ordinary initial ballot, only on the initial vote.
- Ballots are a multiset; their order never affects the count.
- Apply only stated votes and plays. Do not assume other twists, vote losses, or season-specific advantage effects.

## First vote count
Count valid initial ballots after challenge immunity, idol nullification, blocks, and extra votes. If one contestant has a unique highest total, that contestant goes home. If the highest total is shared, a revote is required.

## Revote
- On any initial tie, the tied contestants do not vote.
- Every other attending contestant must vote, and may vote only for one of the tied contestants.
- If revote ballots are missing, report the pending revote and name the eligible revoters; do not invent their ballots.
- If one tied contestant has the highest revote total, that contestant goes home.
- If the revote is tied, go to deadlock.

## Deadlock and rocks
- If the user explicitly stated a unanimous deadlock decision, that named contestant is eliminated.
- Otherwise, ordinary standard format resolves a deadlocked revote by rocks.
- The initial tied contestants do not draw rocks. Challenge-immune and idol-protected contestants do not draw rocks. All other attending contestants are eligible rock drawers.
- If a rock-draw loser was explicitly stated or assumed, that contestant is eliminated.
- If no rock-draw result was stated, report the pending deadlock and name the eligible rock drawers; do not choose a random loser.

## Final-four formats
- If the user explicitly describes a final-four vote: use the same initial vote and revote rules, but a deadlocked revote sends the tied contestants to fire-making instead of rocks. If the fire participants or winner are missing, the result is pending; never predict a fire winner.
- If the user explicitly describes forced fire: there are no votes, no revotes, and no idol/advantage plays at tribal. Use the stated fire pair and winner, or report the missing facts as pending. Never predict the fire challenge.
- Ask which final-four format is meant only when the user's final-four description is ambiguous.

## Alliance and user's own member
- If the user named their own alliance member, evaluate from that person's viewpoint.
- Once an elimination is determined:
  - If the eliminated contestant is the user's named member, that user goes home.
  - If the eliminated contestant is a different alliance member, an ally goes home.
  - If no alliance member is eliminated, the alliance is safe and all named alliance members remain.
  - If any named alliance member is eliminated, the alliance does not survive.
- If no own member was named, that personal result is not specified.
- If the result is pending, the alliance's survival and the user's personal result are pending unless the user's named member is already known to be eliminated.

## Complete and pending results
- If one loser follows from the supplied facts, report it as complete, even when that loser is in the user's alliance.
- If no single loser follows, report the precise pending stage and the missing facts: for example, missing revote ballots, missing rock-draw result, missing fire participants, or missing fire winner.
- Missing random or challenge outcomes are valid pending results, not guesses.

## Filling in the answer
- `scenario` restates the facts as given: the roster, alliance, ordinary votes, revote ballots and plays each in the order the user states them, and each play with the label the user gives it. A play's `target` is the contestant the item is used on: the protected contestant for an idol, the contestant voted for with an extra vote, the contestant whose ordinary ballot is blocked for a vote block. `format` is null for an ordinary council, `challenge_immune` is [] when no one is immune, `revotes` is [] when none were stated, and `resolution_facts` is null when no deadlock decision, rock result or fire detail was stated.
- Ballots counted on the initial vote are the ordinary ballots of voters who were not blocked, plus every extra vote. `nullified_votes` is how many of those counted ballots target an idol-protected contestant.
- `initial_tally` has one entry for every contestant, in roster order: the counted ballots against them that still stand after idol nullification (so 0 for an idol-protected contestant), and 0 for anyone who got no counted ballot. `revote_tally` has the same shape once a revote was held, and is [] otherwise.
- `tied_contestants`, `revote_voters` (every contestant not tied, in roster order), `rock_drawers`, `fire_contestants`, `alliance_remaining`, `idol_recipients` and `blocked_voters` list names in roster order; an unused list is [].
- `extra_votes` lists one entry per extra vote played, its owner as `voter`, in the order of the plays.
- `alliance_survives` is false when an alliance member goes home, true when someone else does, and null while pending; `alliance_remaining` is then the alliance members still in the game, or null while pending.
- `personal_outcome` is `you_go_home` when the perspective member goes home, `ally_goes_home` when another alliance member does, `alliance_safe` when no alliance member does, `awaiting_result` while pending, and `not_specified` when no perspective member was named.
- `resolution` names how the loser was found, or null while pending; `needed_facts` is [] for a complete result.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "scenario": {
    "council": {
      "contestants": [
        "<string>"
      ],
      "alliance": [
        "<string>"
      ],
      "votes": [
        {
          "voter": "<an attending contestant, casting exactly one vote>",
          "target": "<another attending contestant>"
        }
      ],
      "challenge_immune": [
        "<string>"
      ],
      "format": "<one of standard, final_four_vote, final_four_fire, or null>",
      "revotes": [
        {
          "voter": "<an attending contestant, casting exactly one vote>",
          "target": "<another attending contestant>"
        }
      ]
    },
    "plays": [
      {
        "id": "<unique label for this single-use item, 1 to 40 printable trimmed characters>",
        "owner": "<the contestant using the item; can be an ally or opponent>",
        "kind": "<one of idol, extra_vote, vote_block>",
        "target": "<the contestant the item is used on>"
      }
    ],
    "perspective": <text or null: user's named alliance member, or null when unidentified>,
    "resolution_facts": {
      "consensus_eliminated": <text or null: if specified, unanimous decision after a deadlocked revote>,
      "rock_draw_loser": <text or null: only a stated actual/assumed rock result; never inferred from name order>,
      "fire_participants": [
        "<string>"
      ],
      "fire_winner": <text or null: stated actual/assumed fire winner; null means do not predict the challenge>
    }
  },
  "outcome": {
    "stage": "<one of complete, revote_required, deadlock, fire_required>",
    "eliminated": <text or null: null until the supplied facts determine exactly who leaves>,
    "alliance_survives": <true or false or null: null while unresolved; false is a valid calculated losing result>,
    "alliance_remaining": [
      "<string>"
    ],
    "initial_tally": [
      {
        "contestant": "<string>",
        "votes": <a whole number: integer>
      }
    ],
    "nullified_votes": <a whole number: integer>,
    "revote_tally": [
      {
        "contestant": "<string>",
        "votes": <a whole number: integer>
      }
    ],
    "resolution": "<one of initial_vote, revote, rocks, consensus, fire, or null>",
    "tied_contestants": [
      "<string>"
    ],
    "revote_voters": [
      "<string>"
    ],
    "rock_drawers": [
      "<string>"
    ],
    "fire_contestants": [
      "<string>"
    ],
    "needed_facts": [
      "<one of revote_ballots, unanimous_decision_or_rock_result, fire_making_pair, fire_making_winner>"
    ]
  },
  "personal_outcome": "<one of not_specified, you_go_home, ally_goes_home, alliance_safe, awaiting_result>",
  "idol_recipients": [
    "<string>"
  ],
  "blocked_voters": [
    "<string>"
  ],
  "extra_votes": [
    {
      "voter": "<an attending contestant, casting exactly one vote>",
      "target": "<another attending contestant>"
    }
  ]
}
```

Its fields:

- `scenario` (object)
  - `council` (object)
    - `contestants` (list): 2 to 24 unique names; this list's order is only for display
    - `alliance` (list): Nonempty roster subset; supplied alliance labels are assumed facts
    - `votes` (list): One assumed ordinary initial vote per contestant before blocks/extras. Ballot order NEVER affects counting. For final_four_fire use []
      - `voter` (text): An attending contestant, casting exactly one vote
      - `target` (text): Another attending contestant
    - `challenge_immune` (list)
    - `format` (one of `standard`, `final_four_vote`, `final_four_fire` or null): null means standard vote/revote/deadlock/rocks. Four people at a tribe is not automatically the final four. final_four_vote means a final-four vote with fire after a deadlocked revote. final_four_fire means the forced-fire format, with no vote. Use the format stated by the user
    - `revotes` (list): [] when unknown or unused. On an initial tie, only non-tied contestants revote, targeting tied contestants. The result reports missing revotes rather than inventing them
      - `voter` (text): An attending contestant, casting exactly one vote
      - `target` (text): Another attending contestant
  - `plays` (list): All assumed played items, including opponents'; [] for no plays
    - `id` (text): Unique label for this single-use item, 1 to 40 printable trimmed characters
    - `owner` (text): The contestant using the item; can be an ally or opponent
    - `kind` (one of `idol`, `extra_vote`, `vote_block`)
    - `target` (text): The contestant the item is used on
  - `perspective` (text or null): User's named alliance member, or null when unidentified
  - `resolution_facts` (object or null): Use null unless the user has stated a deadlock decision, rock result, or fire details. Missing random/challenge outcomes remain unresolved; do not manufacture them
    - `consensus_eliminated` (text or null): If specified, unanimous decision after a deadlocked revote
    - `rock_draw_loser` (text or null): Only a stated actual/assumed rock result; never inferred from name order
    - `fire_participants` (list): Two stated contestants making fire in forced final-four fire, or [] if unknown; the pair is unordered
    - `fire_winner` (text or null): Stated actual/assumed fire winner; null means do not predict the challenge
- `outcome` (object)
  - `stage` (one of `complete`, `revote_required`, `deadlock`, `fire_required`)
  - `eliminated` (text or null): null until the supplied facts determine exactly who leaves
  - `alliance_survives` (true or false or null): null while unresolved; false is a valid calculated losing result
  - `alliance_remaining` (list or null)
  - `initial_tally` (list)
    - `contestant` (text)
    - `votes` (whole number)
  - `nullified_votes` (whole number)
  - `revote_tally` (list)
    - `contestant` (text)
    - `votes` (whole number)
  - `resolution` (one of `initial_vote`, `revote`, `rocks`, `consensus`, `fire` or null)
  - `tied_contestants` (list): Initial tied contestants; they do not cast revote ballots
  - `revote_voters` (list)
  - `rock_drawers` (list): Deadlock drawers exclude initial tied contestants and protected contestants
  - `fire_contestants` (list)
  - `needed_facts` (list)
- `personal_outcome` (one of `not_specified`, `you_go_home`, `ally_goes_home`, `alliance_safe`, `awaiting_result`)
- `idol_recipients` (list)
- `blocked_voters` (list)
- `extra_votes` (list)
  - `voter` (text): An attending contestant, casting exactly one vote
  - `target` (text): Another attending contestant
