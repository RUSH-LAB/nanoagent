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

## Updates from student PRs

### PR #90 (vxanonymous, vtn6): vtn6: use cases 006-010 for the five triage tasks
- Merged: no: the PR only adds use cases to the five triage tasks, all dropped by the staff review (feedback/unreasonable/), and does not address the drop reason (IT-only on-call work that log and incident tools already do)
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged; the data comes from seeded generators kept outside the repository. Each case attaches dependencies.csv and alerts.csv. Traps the PR lists: an export grouped by service; a critical alert later than a warning; a transitive dependency; an earliest alert that the root explains; a tie broken by name
- Review points it touches: Decision (Drop: IT-only on-call work incident tools do by grouping alerts along the dependency map; a simple rule once written out): not addressed; the new cases are of the same kind. Task prompt: five more prompts
- Your update:

### PR #107 (vxanonymous, vtn6): data-query: a pi variant with one exact query tool, and a v2 prompt follow-up (depends on #90)
- Merged: no: it is built on PR #90 and carries its commit d4a75f056 (cases 006-010 for the five dropped triage tasks), which was not merged, so merging #107 would bring those cases in; its harness work is only measured on these dropped tasks. The PR also adds harnesses/data-query and harnesses/data-query-v2 (pi variants with an MCP server query_server.py, one exact-count query tool over CSV, JSONL or text files), the model qwen/qwen3.7-flash in benchmark/run.py and benchmark/config.yaml, and reports/vtn6/
- What changed: no task change beyond PR #90: it carries #90's cases 006-010 for this task, identical to #90
- Review points it touches: none beyond PR #90's
- Your update:
