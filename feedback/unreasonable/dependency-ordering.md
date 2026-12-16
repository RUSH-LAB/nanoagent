# [ ] dependency-ordering

**Decision: Drop. Duplicate of dependency-order-analyzer, which is dropped too: the same textbook ordering (topological sort) on a GitHub Actions workflow instead of a Docker Compose file, which any model can do without the skill, and GitHub Actions already runs the jobs in the right order by itself**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, CI workflows

Skill summary: It puts the jobs of a GitHub Actions workflow into an order where each job runs after the jobs it needs, or reports that the jobs depend on each other in a cycle

Background (non-technical general description): GitHub Actions is GitHub's built-in automation system, in which a workflow is a set of jobs such as build, test and deploy, and jobs can be declared to wait for other jobs. Developers who maintain these pipelines need to know a valid order to run the jobs, and a circular wait means the workflow is broken

## [ ] Task prompt

- Example: I want to run our CI jobs by hand on my machine before I push, one at a time. In what order do I have to run them so each job's prerequisites are done first?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who writes GitHub Actions workflows can use it, and it can work together with other CI skills
- Unique and specific to the task prompt: No
  - Reason: It works for any workflow file and any needs graph
- Reasonable: No
  - Reason: GitHub Actions already runs jobs in dependency order, and the ordering is a textbook coding exercise
- Why this specific skill: The skill says what counts as a job and a dependency (every entry under jobs, needs as one id or a list, one file at a time) and the answer form
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status and an order the prompt asks for. The status comes from a cycle check on the asked workflow's own needs, computed from the case's yml file with the PyYAML parser, not pasted. Any order with every job once and each after its needs is accepted, as the skill says. Both answer forms are in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks every job appears exactly once and after all its needs, and a cycle must be answered with only Status: cycle
- Corner cases: None found; the cycle check is on the one asked file, so a same-named job in the other workflow of case 003 does not leak in. A job id the YAML parser reads as a boolean (such as on or yes) would break the parsing, but no case has one

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #85 (JamesVescovo24, jv88): jv88: extend and validate five tasks with cases 006–010

- Merged: no, for this task: staff removed dependency-ordering as a drop (bccb901fe); the merge of #85 keeps that removal, resolving the modify/delete conflicts on skill/order-jobs/SKILL.md and verifiers/workflows.py for the deletion; the rest of #85 is merged
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (prerequisites of one job, jobs inside reusable workflows, a workflow after an unmerged patch); SKILL.md states the three requests; the parser verifiers/workflows.py handles them; for a task staff already removed from tasks/
- Review points it touches: Decision (drop: a textbook topological sort on a GitHub Actions workflow): not addressed; the merge conflicts with the staff removal (modify/delete on SKILL.md and workflows.py)
- Your update:
