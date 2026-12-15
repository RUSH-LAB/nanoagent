# Dependency Ordering

[Verifier prompt index](README.md)

I began this review in [H2570](json-schema-migration.md#h2570), which also covers the JSON checkpoint. That message appears once in the JSON record. For H3798, only the part about this task is available.

**Development messages**  [H2570](json-schema-migration.md#h2570), [H2875](dependency-ordering.md#h2875), [H2917](dependency-ordering.md#h2917), [H3798](dependency-ordering.md#h3798), [H3933](dependency-ordering.md#h3933), [H4279](dependency-ordering.md#h4279)

## H2875

**Reproduce dependency defects**

Source file · `04-dependency-ordering/evidence/2026-12-12-verifier-defects/approval-and-questions.txt`

````text
I approve the five proposed Dependency Ordering concepts
for further development, subject to reviewing the existing
verifier defects.

Before implementing cases 006–010, explain the minor
verifier defects you previously identified.

For each defect, provide:

1. The affected file and function.
2. The behavior permitted by the existing skill.
3. An example demonstrating the defect.
4. Whether it could accept an incorrect answer or reject
   a correct answer.
5. Whether it affects the original cases or proposed cases.
6. The smallest appropriate correction, if needed.

Also explain how case 010 will differ substantively from
the existing cycle-detection case 002.

Do not implement changes yet. Do not make model calls.
Preserve all current Invoice and JSON work.
````

## H2917

**Workflow parser corrections**

Source file · `04-dependency-ordering/evidence/2026-12-12-verifier-corrections/corrections-request.txt`

````text
I approve the five Dependency Ordering concepts and the
long transitive cycle for case 010.

I do not approve fixing only defect 1.

Before implementing the new cases, please address the
following during offline task development:

1. Correct answer-block parsing.
2. Preserve YAML job identifiers as text, including
   on, off, yes and no.
3. Deduplicate repeated dependencies.
4. Detect duplicate job identifiers during input validation.
5. Define consistent behavior for empty orders, particularly
   for the upcoming prerequisite-only case.

Keep changes minimal and preserve the behavior and expected
answers of the original five cases.

Test each defect independently and perform regression tests
on the original five cases. Follow the official five-case
checking procedure before adding new cases.

Preserve the verifier-development prompts and test evidence
outside the task directory.

Do not implement cases 006–010 until I supply my handwritten
prompts.

Do not modify the other four tasks, change benchmark
configuration, run paid model calls, commit or push.

Return the complete diff and validation results.
````

## H3798

**Review of the earlier fixes. Only the task-specific excerpt survives.**

Source file · `04-dependency-ordering/prompts/H3798-resume-review.txt`

````text
============================================================
PART 4 — Resume Dependency Ordering
============================================================

Return to the Dependency Ordering task-development stage.

The latest recorded project status is:

- SQL Query Repair
  Task hash: 40f48816
  Cases: 10
  Codex pilot: 10/10 correct
  Mean tool calls: 6.90

- Invoice Reconciliation
  Task hash: 7ad84bb8
  Cases: 10
  Codex pilot: 10/10 correct
  Mean tool calls: 4.30

- JSON Schema Migration
  Task hash: e5c62a23
  Cases: 10
  Codex pilot: 10/10 correct
  Mean tool calls: 5.50

- Dependency Ordering
  Latest recorded task hash: 959a0c3a
  Original five cases present.
  Verifier corrections completed but uncommitted.
  Cases 006–010 awaiting my handwritten prompts.

- Log Failure Detection
  Latest recorded task hash: 60384287
  Original five cases present.
  Further development pending.

Verify this information against the current checkout.
Report any discrepancies without overwriting existing work.

Review the previously completed Dependency Ordering verifier
corrections:

1. Correct answer-block parsing.
2. Preserve YAML job identifiers as text.
3. Deduplicate repeated dependencies.
4. Detect duplicate job identifiers.
5. Define consistent behavior for empty orders.

Confirm that the corrections and associated validation
evidence are preserved and that the official five-case
check was completed successfully before extending the task.

Do not unnecessarily repeat completed validation work.

Resume the five previously approved Dependency Ordering
concepts:

006 — Multi-service release with independent dependencies.

007 — Ordering only the prerequisites required for a
      specified target job.

008 — Dependencies across reusable workflows.

009 — Dependency changes introduced by a pull request
      containing an attached patch.

010 — A long transitive dependency cycle.

For each proposed case, provide:

- The intended real-world scenario.
- The computational challenge.
- How it differs substantively from cases 001–005 and the
  other proposed cases.
- The required starting files.
- Any necessary additions to the shared skill.
- The proposed deterministic verification approach.
- Important boundary conditions.
- Its relevance to the revised research question.
- The information my handwritten prompt must communicate.
- Any outstanding design decisions requiring my approval.

For case 007, explicitly clarify the difference between
including the target job itself and returning only its
prerequisites.

Do not write the natural-language prompts for me.

Ensure the cases remain realistic, independently useful
and compliant with the course requirements.

Do not artificially increase the number of files, introduce
unnecessary inspection operations or design cases to favor
the proposed optimization.

============================================================
PART 5 — Restrictions
============================================================

For this stage:

- Do not implement any harness modifications.
- Do not create pi-prompt or pi-briefing.
- Do not implement the workspace inspection tool.
- Do not begin Task 0.
- Do not run paid model calls or benchmark sweeps.
- Do not access, print or modify credentials.
- Do not modify benchmark configuration.
- Do not modify the other four tasks.
- Do not implement Dependency Ordering cases 006–010 until
  I provide my handwritten prompts.
- Do not commit, push or open pull requests.
- Do not delete or overwrite historical evidence.
- Do not introduce additional research directions without
  my approval.
````

*Editorial note, not part of the message: the recovered excerpt omits 20 lines of the original message here, 13 with text and 7 blank. They close Part 5 and open Part 6, "Expected response", with its heading, its first line and items A to C. Items D to G below belong to Part 6.*

````text
D. Verified current repository and task-development status.

E. A concise review of the five approved Dependency Ordering
   concepts, including the information I need to write each
   prompt.

F. Outstanding decisions that require my input.

G. Confirmation that no unauthorized changes, experiments
   or model calls occurred.

Stop after completing these steps and wait for my five
handwritten Dependency Ordering prompts.
````

## H3933

**Test valid orders and edits**

Source file · `04-dependency-ordering/evidence/2026-12-12-new-cases-006-010/implementation-request.txt`

````text
/write-task dependency-ordering

I approve the five proposed Dependency Ordering concepts,
with the following decisions and refinements.

006 — Multi-service release

Approve cross-service dependencies. Include meaningful
dependencies between services at different stages of execution,
such as one service requiring an intermediate artifact produced
by another service.

Ensure the computational challenge differs substantively from
case 005 beyond simply increasing the number of jobs.

007 — Prerequisites only

The target job itself must be excluded from the returned order.

Include all direct and indirect prerequisites exactly once.
Exclude unrelated jobs, sibling jobs and downstream jobs.

Ensure the target is unambiguously identifiable from my prompt
and the attached workflow.

008 — Reusable workflows

Approve the calling-job/inner-job naming convention.

Include multiple invocations of the same reusable workflow
where appropriate. Ensure dependencies entering and leaving
each invocation are handled correctly.

The verifier must accept every valid expanded ordering.

009 — Pull request patch

Use a single-commit patch.

Include meaningful additions, removals and modifications to
dependencies. Ensure the original workflow's execution order
is invalid after applying the patch.

The verifier must independently reconstruct the updated
workflow from the starting files.

010 — Long transitive cycle

Approve a long indirect dependency cycle surrounded by
otherwise valid dependency chains.

Ensure no job depends directly on itself and no pair of jobs
depends directly on each other.

Several jobs should be executable before the cyclic
dependency prevents completion.

SHARED SKILL

I approve the three necessary backward-compatible skill
additions for cases 007, 008 and 009.

Preserve the original five prompts, attachments, expected
answers and existing corrected verifier behavior.

MY HANDWRITTEN PROMPTS

006:
We are releasing a new software product that uses several of our services, but we only have one runner available. Can you determine the order we should execute the services to complete the release?

007:
We need to deploy an emergency hotfix as soon as possible. Can you find which jobs need to finish before ‘production-fix’ starts and the order in which to run them?

008:
Our pipeline has the same reusable deployment workflow for staging and production. I need to understand the execution order for the individual jobs within the deployments from the workflow files. 

009:
One of my teammates submitted a pull request that changes our program. Before I approve it, tell me the order the jobs would run if we merged the pull request.

010:
I have been reorganizing our CI workflow, can you show me the order in which jobs in the updated workflow should be executed?

IMPLEMENTATION AND VALIDATION

Implement the five approved cases using my prompts verbatim.

If any prompt is ambiguous, repeats shared skill rules,
conflicts with the course requirements or prevents
deterministic verification, identify the issue and ask me
to revise it before implementing that case.

Follow the official write-task workflow.

1. Preserve the existing five verifier corrections.
2. Verify that the saved official five-case check applies
   to the current task version before adding new cases.
3. Create realistic starting files for each new case.
4. Keep all implementation changes minimal.
5. Compute expected answers programmatically from the
   actual starting files.
6. Test correct, incorrect, missing, malformed and
   boundary-case answers for every new verifier.
7. Test alternative valid topological orderings.
8. Confirm that changing relevant starting-file contents
   changes the computed expected result.
9. Perform regression testing on cases 001–005.
10. Confirm all ten cases differ substantively.
11. Review each prompt against the updated shared skill.
12. Preserve development prompts, validation scripts,
    results and supporting evidence outside the task
    directory in the existing report evidence location.

RESEARCH INTEGRITY

Our revised hypothesis concerns consolidating initial
workspace inspection.

Design each case according to its natural computational
requirements. Do not artificially introduce additional
files, unnecessary inspections or other characteristics
intended to favor the proposed optimization.

RESTRICTIONS

- Work only on dependency-ordering.
- Do not modify the other four tasks.
- Do not implement any harness modifications.
- Do not begin Task 0.
- Do not run a difficulty pilot or paid model calls.
- Do not access, print or modify credentials.
- Do not modify benchmark configuration.
- Do not commit, push or open pull requests.

Return the complete implementation summary, validation
results, task hash, Git status and any remaining concerns.

Prepare a review ZIP following the same procedure used
for SQL Query Repair, Invoice Reconciliation and JSON
Schema Migration, including a file manifest and checksums.

Stop after completing offline implementation and validation.
````

## H4279

**Case 006 revision**

Source file · `04-dependency-ordering/evidence/2026-12-12-prompt-006-revision/revision-request.txt`

````text
The Dependency Ordering review bundle has passed independent
review.

All 39 file checksums match, the complete task hash was
independently reproduced as c86eb72c, and all 782,970 valid
execution orders across cases 006–009 were accepted by the
order-checking function.

The independent review also confirmed the six-job cycle in
010 and verified that the case 009 patch reconstruction
matches git apply exactly.

I approve the implementation, subject to one minor prompt
revision.

CASE 006

Replace the existing prompt with my finalized wording:
We are releasing a new software product that uses several of our services, but we only have one runner available. Can you determine the execution order of the release workflow’s jobs to complete the release?
Preserve all other prompts, starting files, skill rules,
verifiers and expected answers.

REVIEW AND COMMIT

1. Confirm the current repository state and existing task hash.
2. Apply only my approved prompt revision.
3. Confirm that the revised prompt remains consistent with
   the shared skill and intended answer.
4. Recompute and report the complete task hash.
5. Verify that every expected answer remains unchanged.
6. Preserve the revised prompt and validation evidence in
   the external report evidence directory.
7. Stage all intended Dependency Ordering files, including
   the 17 previously untracked files.
8. Verify that exactly the intended task files are staged.
9. Preserve the generated patch whitespace in 184.patch.
   Investigate any unrelated whitespace warnings.
10. Commit the completed task locally with the message:

Extend and validate Dependency Ordering cases 006-010

11. Confirm the committed task hash, commit ID, branch,
    working tree status and the unchanged hashes of the
    other four tasks.

Do not push or open a pull request.
Do not run the difficulty pilot.
Do not access or modify credentials.
Do not begin Task 0.
Do not implement any harness changes.

Stop after the local commit and verification.
````

# Supporting records

These items are listed separately from the 22 development messages.

## H2836

**Recorded command for the Dependency Ordering task**

Source file · `04-dependency-ordering/prompts/H2836-write-task.txt`

````text
<command-message>write-task</command-message>
<command-name>/write-task</command-name>
<command-args>dependency-ordering</command-args>
````

## H3981

**Menu selections for cases 008 and 006**

The interface supplied the questions and recorded my choices. The later message [H4279](dependency-ordering.md#h4279) revises the wording for case 006.

Source file · `04-dependency-ordering/evidence/2026-12-12-new-cases-006-010/questions-and-answers.txt`

````text
Your questions have been answered: "Case 008: your prompt asks for the order of "the individual jobs within the deployments". The pipeline also has jobs outside them (such as build, or a check between staging and production). Which jobs should the correct answer list?"="Only jobs inside deployments (Recommended)", "Case 006: your prompt asks for the order to "execute the services", but the answer must list the workflow's jobs, and one service has several. Keep the prompt?"="Keep it as written (Recommended)". You can now continue with these answers in mind.
````
