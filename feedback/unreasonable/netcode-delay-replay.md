# [ ] netcode-delay-replay

**Decision: Drop. The game server already decides whether each shot hit, with lag compensation, as it runs, so re-deciding it from the server's own log is a game developer's debugging job, not an everyday need; rewinding the target and measuring the distance is a general coding exercise any model can do without the skill**

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, multiplayer game servers

Skill summary: In an online shooting game, players see each other slightly late because of network delay; from the server's log it works out which shots really hit once that delay is allowed for, and which hit came first

Background (non-technical general description): In online multiplayer shooting games, players see the world slightly in the past because of network delay, so the server uses lag compensation: it rewinds the targets to where they were when the shooter fired, to decide fairly whether a shot hit. Game developers who build and debug servers need to check such decisions against the server's logs

## [ ] Task prompt

- Example: A player's support ticket says the server ate their shots last round, so I pulled the shot log and the target's position history. That server is on our standard config: 100 ms interpolation delay, rewinds capped at 300 ms, 10 unit hit radius. Which shots should have counted, and which one actually landed first in game time?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one server's lag compensation method and its shot log and target history formats
    - Why bundle: Anyone who works on game servers can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any shot log and any server settings
- Reasonable: No
  - Reason: The game server already makes this decision, and only its developers would re-check it
- Why this specific skill: The rewind formula, the limits on old shots and history, and the rounding of positions are defined only in the skill
- Could other common skills do it: No
  - Reason: Other common skills would not know this exact rewind formula or its boundary rules, which are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the hits and the first hit the prompt asks for. The expected lines are computed by rewind_shot in verifiers/rewind.py from each case's shots.csv and target_history.csv, with the server settings typed in from the prompt. Both lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the exact list of shot ids in log order and the first hit
- Corner cases: None found; ties on rewound time go to the earlier shot in the log, as the skill says, and the list must use the ", " separator the skill gives

Feedback from human on verifiers:

TBA
