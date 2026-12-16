# [ ] container-stow-planner

**Decision: Drop. The ship is an invented 12-container toy deck with its rules summarized, a realistic version would need ship data and dangerous-goods rules that are not public, and trying every swap against the rules is a general coding puzzle any model can do without the skill**

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, ship stowage

Skill summary: A small cargo ship's deck holds 12 shipping containers, in 4 stacks of 3; given a draft that says which container goes where and breaks some loading rule, it tries swapping every pair of containers and lists each swap after which every rule is kept, for example no heavy box on a light one and no box on top of one that gets unloaded earlier

Background (non-technical general description): Cargo ships carry shipping containers stacked in piles on deck. Before loading, a planner decides which container goes in which spot. The plan has to follow rules: heavy boxes go under light ones, a box for an early port must not be buried under one for a later port, refrigerated boxes need a spot with a power socket, dangerous goods must stay away from food in refrigerated boxes, and the ship must not lean too much to one side. The rules are summarized in the skill

## [ ] Task prompt

- Example: Thursday's Aleutian run: the planning tool rejected the deck plan and our planner has already gone home. Her draft and the loading list are attached. We call at Kodiak first, then Dutch Harbor and Akutan, and Adak last. On this ship the reefer sockets are on the bottom tier of stacks 1 and 3 and the top tier of stack 4. Each deck stack is good for 58 tonnes, and the chief mate won't sail with more than 54 tonnes between port and starboard. Is there one swap of two boxes that gets it through?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes this feeder ship's deck of four stacks with three tiers and its own set of stowage rules
    - Why bundle: Any planner of a small container ship can use it, and it can work together with other shipping skills
- Unique and specific to the task prompt: No
  - Reason: It works for any draft plan and loading list for this deck
- Reasonable: No
  - Reason: Real planners fix stowage plans in software built for their ship; this deck of 12 containers is invented, and trying every swap is a general coding puzzle
- Why this specific skill: The answer depends on the skill's rules, such as which neighbours count and that exactly the limit is fine
- Could other common skills do it: No
  - Reason: General shipping knowledge does not give these exact rules, and the run has only the skill and the two files

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the swaps the prompt asks for. The expected list is computed in stow.py by trying every swap of the draft against rules.py, with the rotation, plugs and limits typed from the prompt (they match). The Swap line format and the sort are stated in the skill
- Too vague, what it would miss: Not too vague; every fixing swap must be listed once, and any other swap is rejected
- Corner cases: A container with an IMDG class that is also a reefer is treated as hazmat only in stow.py, while the skill says it is both; no case has one

Feedback from human on verifiers:

TBA
