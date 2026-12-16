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
