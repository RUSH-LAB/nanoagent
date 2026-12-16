# [ ] triage-blast-radius

**Decision: Drop. Developer/IT-only work (an on-call engineer sizing an outage), which log tools such as Datadog, Splunk or Grafana answer with one query; filtering the 5xx rows and counting distinct users per endpoint is a basic data exercise any model does without the skill**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, incident response

Skill summary: It sizes an outage from a web access log by finding which endpoint's server errors reached the most users and how many users hit any server error at all

Background (non-technical general description): When a website or online service has an outage, on-call engineers review its access log, a record of every request the servers handled. They use it to judge how serious the incident is by seeing how many users were affected. Server errors are failed requests that are the service's fault, not the user's

## [ ] Task prompt

- Example: Rough afternoon on Halloween, and I've been asked to write the incident summary. Attached is the load balancer's access log from noon on the 31st to noon the next day. For the summary I need to know which endpoint's server errors reached the most users and how many that was, and how many users got a server error from anything at all.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the access log export has the columns ts, client_ip, user_id, endpoint, status and latency_ms, and counts people by user_id
    - Why bundle: Any engineer with an access log can use it, and it can work together with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any access log and any outage
- Reasonable: No
  - Reason: IT-only work that log tools already do; a basic data exercise
- Why this specific skill: Counting distinct users, not requests or IPs, and reporting every tied endpoint
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the widest endpoint, its user count and the total users hit. The expected lines are computed from the case's CSV by the solver in verifiers/radius.py and blast.py, and the answer format is in the skill
- Too vague, what it would miss: Not too vague; it compares the endpoint line(s) and both counts exactly
- Corner cases: Lines are compared as a sorted set with case ignored (radius.py:38), so the order of the lines is not enforced. The solver splits rows on commas (checks.py:49), which would break on quoted commas, but none of the five logs has them

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #90 (vxanonymous, vtn6): vtn6: use cases 006-010 for the five triage tasks
- Merged: no: the PR only adds use cases to the five triage tasks, all dropped by the staff review (feedback/unreasonable/), and does not address the drop reason (IT-only on-call work that log and incident tools already do)
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged; the data comes from seeded generators kept outside the repository. Each case attaches an access log CSV of 11,000-20,000 rows. Traps the PR lists: two endpoints tied on users; users counted once across endpoints; a scraper behind NAT; 599 and 501 counting as 5xx; a retry storm
- Review points it touches: Decision (Drop: IT-only on-call work log tools answer with one query, a basic data exercise): not addressed; the new cases are of the same kind. Task prompt: five more prompts
- Your update:

### PR #107 (vxanonymous, vtn6): data-query: a pi variant with one exact query tool, and a v2 prompt follow-up (depends on #90)
- Merged: no: it is built on PR #90 and carries its commit d4a75f056 (cases 006-010 for the five dropped triage tasks), which was not merged, so merging #107 would bring those cases in; its harness work is only measured on these dropped tasks. The PR also adds harnesses/data-query and harnesses/data-query-v2 (pi variants with an MCP server query_server.py, one exact-count query tool over CSV, JSONL or text files), the model qwen/qwen3.7-flash in benchmark/run.py and benchmark/config.yaml, and reports/vtn6/
- What changed: no task change beyond PR #90: it carries #90's cases 006-010 for this task, identical to #90
- Review points it touches: none beyond PR #90's
- Your update:
