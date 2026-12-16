# [ ] triage-heavy-hitters

**Decision: Drop. Same as triage-blast-radius: IT-only on-call work (finding which endpoint a spike of server errors comes from) that monitoring tools already show by endpoint; counting 5xx per endpoint and its share of traffic is a basic data exercise any model does without the skill**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, incident response

Skill summary: It finds which endpoint is behind a spike of server errors in a web access log, with exact counts, and says whether that endpoint is a high-traffic one

Background (non-technical general description): When an online service starts failing, on-call engineers examine the load balancer's access log, the record of requests arriving at the service. They need to find which part of the service is behind a spike of server errors, and whether it is a heavily used part, to decide where to focus

## [ ] Task prompt

- Example: Our error rate alarm went off this afternoon and the checkout team swears it isn't them. I've attached the load balancer's access log export from 1pm to 5pm UTC. Which endpoint are the 5xx errors coming from, and is it one of our high-traffic endpoints (10% or more of all requests)?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the load balancer export with the columns ts, client_ip, user_id, endpoint, status and latency_ms
    - Why bundle: Any on-call engineer can use it, and it can work together with other triage skills
- Unique and specific to the task prompt: No
  - Reason: It works for any access log and any 5xx spike
- Reasonable: No
  - Reason: IT-only work that monitoring tools already do; a basic count
- Why this specific skill: The answer needs exact counts and a traffic share over all requests, not the share of errors
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the endpoint, its 5xx count, all 5xx and the high traffic answer the prompt asks for. The expected lines are computed from the case's access_log.csv by the student's exact_counts in triage.py, with the threshold taken from the prompt (10, or 5 in case 005). The four-line format is in the skill
- Too vague, what it would miss: Not too vague; it compares each line exactly and rejects extra lines
- Corner cases: The comparison is exact and case sensitive, so "High traffic: Yes" is rejected though the skill only shows lowercase yes or no. A tie for most 5xx raises an error when the verifier is loaded (triage.py:27), so the cases cannot hold one

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #90 (vxanonymous, vtn6): vtn6: use cases 006-010 for the five triage tasks
- Merged: no: the PR only adds use cases to the five triage tasks, all dropped by the staff review (feedback/unreasonable/), and does not address the drop reason (IT-only on-call work that log and incident tools already do)
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged; the data comes from seeded generators kept outside the repository. Each case attaches an access_log.csv window. Traps the PR lists: 429s outnumber every 5xx; a winner that leads only on 501 and 599; a hotspot at exactly 10.000%; lines moved to 15% and 5%
- Review points it touches: Decision (Drop: IT-only on-call work that monitoring tools show by endpoint, a basic counting exercise): not addressed; the new cases are of the same kind. Task prompt: five more prompts
- Your update:

### PR #107 (vxanonymous, vtn6): data-query: a pi variant with one exact query tool, and a v2 prompt follow-up (depends on #90)
- Merged: no: it is built on PR #90 and carries its commit d4a75f056 (cases 006-010 for the five dropped triage tasks), which was not merged, so merging #107 would bring those cases in; its harness work is only measured on these dropped tasks. The PR also adds harnesses/data-query and harnesses/data-query-v2 (pi variants with an MCP server query_server.py, one exact-count query tool over CSV, JSONL or text files), the model qwen/qwen3.7-flash in benchmark/run.py and benchmark/config.yaml, and reports/vtn6/
- What changed: no task change beyond PR #90: it carries #90's cases 006-010 for this task, identical to #90
- Review points it touches: none beyond PR #90's
- Your update:
