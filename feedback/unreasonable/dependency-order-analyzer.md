# [ ] dependency-order-analyzer

**Decision: Drop. Ordering services by their dependencies is a textbook coding exercise (topological sort) any model can do without the skill, and Docker Compose already works out the order and reports any loop by itself**

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, container deployment

Skill summary: It works out the order in which to start the services in a Docker Compose file so each comes up after what it depends on, or finds the dependency cycle that makes this impossible

Background (non-technical general description): Docker Compose is a common tool for running an application made of several connected services, such as a web app, a database and a cache, from one configuration file. Services declare which others they depend on, so developers and operators need a valid start-up order, and a circular dependency makes that impossible

## [ ] Task prompt

- Example: We're moving our dev stack off Compose and I need to bring the services up by hand in the right order. Here's the docker-compose.yml. What order should I start them in?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who runs a Docker Compose project can use it, and it can work together with other deployment skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Compose file, not just these five
- Reasonable: No
  - Reason: Docker Compose already works out the start order and reports loops, and the ordering is a textbook coding exercise
- Why this specific skill: The skill fixes what counts as a dependency (both depends_on forms, whatever the condition), the alphabetical tie rule and the form of the cycle line
- Could other common skills do it: No
  - Reason: A topological sort is standard, but the exact order the verifier needs depends on the alphabetical tie rule and the answer form, which are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the start order or the cycle the prompt asks for. The expected order is computed from the case's own compose file by analyze_dependencies (Kahn with the first name in plain order), not pasted. A cycle is accepted if it is a real closed loop of distinct services, as the skill says any one is right. Both answer lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; a start order must match exactly, and a cycle is checked edge by edge against depends_on, so a made-up loop or a path that is not closed is rejected
- Corner cases: None found; a self-dependency would be accepted as a cycle of one service written twice. Uppercase and lowercase names sort by plain character order in both the solver and the skill

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #100 (WyattBellinger, wb20): Wb20 task cases
- Merged: no: the task was dropped (unreasonable/) and its folder deleted by staff in bccb901fe after the PR's base; the PR adds cases 006-010 and a line in its SKILL.md, a modify/delete conflict with that deletion. The deletion is kept (the PR's files for this task left out, as the manager's rule for a staff-deleted dropped task says); the rest of PR #100 is merged
- What changed: skill/plan-installation/SKILL.md: a new sentence, 'Resolve YAML aliases and merge keys before reading depends_on. If a service defines its own depends_on, that value replaces the inherited one in full.'; use-cases/006-010.json with files/ (docker-compose.yml or compose.yaml) and verifiers/verifier_006-010.py: 006 a transcoding farm moving to systemd units; 007 an old file with links; 008 optional (required: false) depends_on entries; 009 a circular dependency to locate; 010 start order for an onboarding doc
- Review points it touches: Decision: unchanged, the task stays dropped and deleted; nothing in the PR addresses its reason (a topological sort any model does; Docker Compose already orders services and reports loops)
- Your update:
