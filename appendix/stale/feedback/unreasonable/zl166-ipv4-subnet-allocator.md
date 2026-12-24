# [ ] zl166-ipv4-subnet-allocator

**Decision: Drop. IT-only network work that free subnet (VLSM) calculators already do, and a textbook networking-course exercise (round each group up to a power of two, place the largest first) any model does without the skill**

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, network addressing

Skill summary: It lays out network subnets for a list of host requirements inside a given address block, largest first and properly aligned, or says they do not fit

Background (non-technical general description): IPv4 is the long-standing system of internet addresses, and network engineers divide a block of addresses (written in CIDR notation) into smaller subnets for different groups of devices. Each subnet has to be a certain size and start at a properly aligned address. Network administrators do this planning when setting up an office or data center network

## [ ] Task prompt

- Example: We're standing up the new staging environment in 10.20.30.0/24 and I need to split it up. The api tier will have about 60 instances, batch workers 20, db 14 (primaries plus replicas), cache 6, then admin and vpn need 2 each, and dns and ntp just 1 box each. What subnets should each get?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one team's carving rules: no /31 or /32, no spare addresses for a gateway or growth, largest first, equal sizes by name, and no partial plan
    - Why bundle: Any network team planning subnets can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any base block and list of host counts
- Reasonable: No
  - Reason: IT-only work that subnet calculators already do
- Why this specific skill: The layout depends on the team's own sizing and placement rules, so that plans are reproducible
- Could other common skills do it: No
  - Reason: Subnetting is well known, but the exact choices (smallest /30, no spare, order of placement, does not fit with no partial plan) are only in the skill, so another skill would lay it out differently

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each subnet and the fit. The expected lines are computed by allocate.py (the student's allocator) from the block and host counts in the prompt or the attached csv, following the skill's sizes and order. The line format is in the skill's Output format. It ignores case and spacing, which the skill does not mention
- Too vague, what it would miss: Not too vague; every name, CIDR and usable count is compared, and the number of lines must match
- Corner cases: Case 002 needs 264 addresses in a /24, so the right answer is does not fit. The sort of names is case-sensitive in code but all names here are lowercase

Feedback from human on verifiers:

TBA
