# [ ] triage-root-cause

**Decision: Drop. Same as the other triage tasks: IT-only on-call work that monitoring and incident tools (Datadog, PagerDuty, Dynatrace) already do by grouping alerts along the dependency map; with the author's rule written out (a service whose dependency also alerts is explained by it) it is a simple walk through the dependency list**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, incident response

Skill summary: It works out which service actually broke in an outage from the service dependencies and the alerts that fired, how many alerting services it took down, and which other failures are independent

Background (non-technical general description): Online services are built from many smaller services that depend on each other, so when one fails, others that rely on it raise alerts too. On-call engineers need to tell the true source of an outage from the services merely affected by it, and spot failures that are unrelated. They use a service catalog that records which service depends on which

## [ ] Task prompt

- Example: help, everything's red and I'm alone on call tonight. the alert export and the catalog's dependency dump are attached. which service is the real culprit, how many of the alerting services is it behind, and is anything failing separately?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the catalog's dependency export (service,depends_on) and the alert export (fired_at,service,alert,severity)
    - Why bundle: Any on-call engineer can use it, and it can work together with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any outage with a dependency list and alerts
- Reasonable: No
  - Reason: IT-only work that incident tools already do
- Why this specific skill: A service with an alerting dependency is explained by it, and only alerting services count as taken down
- Could other common skills do it: No
  - Reason: The candidate rule, the count of alerting dependents and the tie order are only in the skill, and a common skill would likely pick the earliest alert

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the root cause, how many it took down and the other sources. The expected lines are computed from the two CSV files by root_cause() in checks.py, and the three-line format is in the skill
- Too vague, what it would miss: Not too vague; it compares the root cause and count exactly and the other sources as a sorted set
- Corner cases: The other sources must be separated by ", " exactly (outage.py:44), so "a,b" is rejected, but the skill says that separator. The first alert time per service is taken as the minimum of the ISO text, which is right for the same format

Feedback from human on verifiers:

TBA
