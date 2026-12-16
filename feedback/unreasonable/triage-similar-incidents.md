# [ ] triage-similar-incidents

**Decision: Drop. Same as the other triage tasks: IT-only on-call work that incident tools (PagerDuty, Opsgenie) already offer as "similar incidents"; the answer depends on the author's own similarity measure (overlap of three-word phrases), so a better match by meaning can be marked wrong**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, incident response

Skill summary: It finds the past incident whose notes most closely resemble a new incident's, so the responder can see how it was fixed before

Background (non-technical general description): Engineering teams keep a history of past incidents, with notes on what happened and how it was fixed. When a new incident occurs, the on-call engineer looks for the most similar earlier one to reuse its fix, which is a standard part of incident response

## [ ] Task prompt

- Example: Just got paged for inventory-db. The alert notes say: "inventory-db primary at 100% CPU since 16:20 UTC. Slow query log is full of the stock reconciliation query doing a sequential scan on stock_levels. Replication lag on both replicas is above 90 seconds and product pages are showing stale stock counts." Our incident history export is attached. Has this happened before? Which past incident is it, so I can see how it was fixed?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the team's incident history export in JSON Lines with id, service, summary and resolution
    - Why bundle: Any on-call engineer can use it, and it can work together with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any new incident and any history export of this shape
- Reasonable: No
  - Reason: IT-only work that incident tools already do, with the author's own similarity measure
- Why this specific skill: The closeness is the Jaccard index over three-word phrases, which the skill defines
- Could other common skills do it: No
  - Reason: The phrase size, the word rule and the tie rule are only in the skill, and a general agent would compare single words or judge by eye

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks which past incident is closest. The expected ids are computed from the case's history by similar.py using the notes typed in from the prompt, and the Match lines are in the skill
- Too vague, what it would miss: Not too vague; it needs exactly the set of highest-similarity ids, ties included
- Corner cases: The notes are pasted into each verifier, so a model that compares a different text (for example adding the service name from the prompt) could get another winner. The answer lines are compared as a sorted set with case ignored (similar.py:38), so their order does not matter

Feedback from human on verifiers:

TBA
