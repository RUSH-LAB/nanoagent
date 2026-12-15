# SQL Query Repair

[Verifier prompt index](README.md)

The messages cover the review of the supplied queries, read-only execution, date boundaries and tests of equivalent SQL.

**Development messages**  [H460](sql-query-repair.md#h460), [H567](sql-query-repair.md#h567), [H819](sql-query-repair.md#h819), [H1008](sql-query-repair.md#h1008), [H1091](sql-query-repair.md#h1091)

## H460

**Original case review**

Source file · `01-sql-query-repair/prompts/H460-initial-review.txt`

````text
We are beginning the task-development stage described in handoff.md.

My original research idea remains unchanged: if an agent sees the same structured data a second time, replacing repeated data with a short reference could reduce tokens while maintaining task correctness.

For now, we will work exclusively on sql-query-repair.

Follow the official /write-task workflow and its Section 6 checklist.

I will personally write all five additional natural-language use-case prompts. Do not write them for me.

Before implementing anything:

- Examine the original skill, cases 001–005, input databases, environment, and verifiers.
- Explain what each original case tests.
- Identify the computational rules already established by the skill.
- Identify meaningful situations that the original five cases do not cover.
- Suggest five distinct case concepts that represent realistic SQL repair requests.
- Consider natural opportunities for repeated structured data, similar but nonidentical data, and cases without repetition.
- Do not require unnecessary repeated reads or add files solely to benefit my proposed optimization.
- Identify which concepts require changes to the existing skill or shared verifier, if any.
- Prefer preserving the original five cases and their behavior.

For each suggested concept, describe the scenario, necessary input files, intended computational challenge, expected output, and how a deterministic verifier could calculate the correct result.

Do not provide finished natural-language user prompts. I will write those myself after reviewing your suggestions.

Do not modify files, create cases, implement the harness, execute model experiments, commit, or push anything during this initial review.

Stop after presenting the case concepts and any concerns.
````

## H567

**Reproduce defects and test corrections**

Source file · `01-sql-query-repair/evidence/2026-12-12-verifier-correction/development-prompt.txt`

````text
I approve correcting the existing SQL Query Repair verifiers and reorganizing the skill's output requirements.

We are still in the task-development stage of handoff.md, before Task 0. Follow the official /write-task sql-query-repair workflow and its Section 6 checklist.

For this step, work exclusively on the original five SQL Query Repair use cases.

**Approved changes**

1. Fix the verifier so that it calculates and checks the expected results using each case's actual starting database, rather than relying exclusively on built-in test databases.

2. Retain useful existing generalization tests. The agent's query must work on the supplied database and on appropriate additional test data.

3. Accept legitimate read-only SQL queries using common table expressions (WITH) when they satisfy the existing skill requirements.

4. Move the relevant query and result requirements under the skill's Output format section, as required by the official checklist. Preserve their meaning.

**Verifier safety and correctness**

- Do not execute arbitrary agent-generated Python or shell code.
- Restrict submitted SQL to a single read-only query.
- Ensure that accepting WITH does not permit INSERT, UPDATE, DELETE, or other database modifications.
- Use read-only database access and appropriate execution safeguards.
- Compute the expected results independently of the submitted query.
- Preserve the original expected column names, column order, row multiplicity, and permitted row-order behavior.
- Use the original starting inputs for verification, not an agent-modified database.
- Do not introduce additional rules that are not supported by the task or skill.

**Required validation**

Before modifying the verifier, reproduce the existing SUM(DISTINCT ...) defect and rejection of a legitimate WITH query.

After the correction, demonstrate that:

- All five original correct answers pass.
- Incorrect starter queries fail.
- Incorrect SUM(DISTINCT ...) answers fail where appropriate.
- Valid equivalent queries using WITH pass.
- Missing, malformed and incorrect answers fail.
- Queries with changed results fail.
- Multiple SQL statements and database-modifying statements fail.
- Editing a temporary copy of the input database changes the expected answer appropriately.
- The original database files remain unchanged.
- The official ./run.sh check task=sql-query-repair passes.
- Ruff and git diff --check pass.

Use temporary copies for destructive and boundary-case tests.

**Decisions about the additional cases**

I am considering retaining concepts 1, 2, 3 and 5.

For concept 4, I prefer investigating backward compatibility between legacy and updated database exports, where the same repaired report must work correctly on both. Both database attachments should have a genuine purpose.

Do not implement these additional cases yet. I will personally write the five natural-language prompts.

**Restrictions**

Do not modify the original five use-case prompts or their attachments.

Only make the necessary changes to the SQL Query Repair verifier implementation and skill. If another file requires modification, explain why before proceeding.

Do not modify any other task, benchmark infrastructure or harness.

Do not run model experiments, commit, push or open a pull request.

**Completion summary**

Provide:

1. The original verifier defects and reproducible examples.
2. Every file modified and the reason.
3. An explanation of the corrected verifier.
4. The complete validation results.
5. The original and updated SQL task hashes.
6. Confirmation that the other four task hashes remain unchanged.
7. Any remaining limitations.
8. Your assessment of whether the original five cases now satisfy the official checklist.

Preserve this development prompt and its validation evidence for report Section 2.

Stop after completing these corrections. Do not create cases 006–010.
````

## H819

**Date and revenue boundaries**

Source file · `01-sql-query-repair/evidence/2026-12-12-test-data-and-safeguards/development-prompt.txt`

````text
I approve the SQL verifier corrections completed so far.

Before creating cases 006–010, I authorize one final targeted improvement to the validation of the original five cases.

Continue following the official /write-task sql-query-repair workflow and its Section 6 checklist.

**1. Improve the built-in test databases**

First confirm that each proposed boundary condition is consistent with the original prompts, skill requirements, and database schema.

Where applicable, add test data that detects:

- Incorrect date filters that ignore the reporting year.
- Incorrect status filters that treat every non-CLOSED order as OPEN.
- Incorrect exclusion of regions with legitimate zero revenue.
- Incorrect exclusion of regions with legitimate negative revenue, but only if negative payments are permitted by the original task.

Include boundary dates immediately before, on, and after the specified reporting cutoff where relevant.

Do not invent new business rules. If a proposed test condition is not supported by the existing task, explain why and omit it.

Only modify the built-in verifier test data and any strictly necessary supporting verifier code. Preserve all original use-case prompts and attached databases.

**2. Review execution safeguards**

Review the increase in SQLite's execution limit from 10 million to one billion steps.

Confirm that:

- Legitimate SQL solutions are not incorrectly rejected.
- Excessively expensive or nonterminating queries cannot stall the verifier indefinitely.
- Existing database-modification protections remain effective.
- Excessive memory consumption is adequately bounded.

Use the smallest necessary correction if an actual problem is found. Do not introduce unnecessary dependencies or change the shared benchmark infrastructure.

**3. Validate the final changes**

Demonstrate that:

- All previously accepted legitimate solutions still pass.
- Queries with the newly identified incorrect logic fail.
- The previous verifier validation tests continue to pass.
- All five original use cases pass the official checker.
- Ruff and git diff --check pass.
- Original prompts and attachments remain unchanged.
- The other four project tasks remain unchanged.

**4. Preserve evidence**

Save the development prompt, test script, results, and relevant changes outside the task directory for inclusion in report Section 2.

Keep the previous validation evidence intact.

**5. Return a completion summary**

Include:

- Boundary conditions added and their justification.
- Any proposed conditions omitted and why.
- Examples of incorrect queries that previously passed but now fail.
- Execution safeguards and their limitations.
- Complete validation results.
- Files modified.
- Updated SQL task hash.
- Confirmation that the other task hashes remain unchanged.
- Any remaining concerns.

Do not create cases 006–010, make benchmark model calls, modify the harness, commit, or push anything.

Stop when this validation step is complete.
````

## H1008

**Execution safeguards**

Source file · `01-sql-query-repair/evidence/2026-12-12-test-data-and-safeguards/development-prompt-2.txt`

````text
The boundary-test results look satisfactory. Given the project deadline, please prioritize completing the current verifier corrections rather than expanding the stress-testing scope.

Check whether the existing benchmark already imposes an effective wall-clock timeout on verifier execution. Confirm that the final safeguards do not reject the legitimate queries in your validation suite or affect subsequent answers judged in the same process.

Complete the remaining essential regression tests using bounded execution times. Do not restart lengthy stress tests merely to obtain more precise measurements. Record any timed-out or incomplete tests transparently.

Run the official task checker, Ruff, and git diff --check. Preserve the development prompts and validation evidence.

Provide your final completion summary, updated task hash, and remaining limitations.

Do not create cases 006–010 yet. I have personally drafted their prompts and will provide them during the next stage.

Do not invoke a new task-authoring workflow, commit changes, or run model experiments until I authorize the next step.
````

## H1091

**New databases and alternative queries**

Source file · `01-sql-query-repair/evidence/2026-12-12-new-cases-006-010/implementation-request.txt`

````text
/write-task sql-query-repair

Implement and validate my approved new SQL Query Repair cases 006–010.
This is the task-development stage of my restarted COMP 580 project.

PROJECT CONTEXT

Work in ~/student-benchmark-restart on comp580-restart-tasks.

Read README.md, announcement/final-project.md, announcement/handoff.md,
and the full write-task skill. Follow their task-authoring requirements.

The original five cases have already received verifier corrections.
The latest reported SQL task hash is fb619ca8. Seven SQL task files are
currently modified. Preserve this existing work.

My original project hypothesis remains:
If an agent sees the same structured data a second time, replacing the
repeated data with a short reference could reduce tokens while maintaining
task correctness.

This step is only about the SQL task. Do not implement or change a harness.

SCOPE

1. Confirm the working directory, branch, current changes, and SQL task
   hash before editing. Do not reset or discard existing changes.

2. Run the official check on the original five cases before adding the
   new cases. Preserve the prompts, databases, and broken starter queries
   for cases 001–005.

3. Add cases 006–010 using the exact approved prompt paragraphs below.
   The case labels are organizational labels, not part of the JSON
   prompt strings. Do not rewrite, shorten, or supplement the paragraphs.

4. Create the real attachments each paragraph describes:
   - A deliberately faulty SQL query and a SQLite database for 006,
     007, 008, and 010.
   - A deliberately faulty SQL query and both SQLite database versions
     for 009.
   Ensure every referenced attachment is actually copied into the
   case's workspace.

5. Use realistic, coherent data that makes the intended query defects
   observable. Do not add random filler, unnecessary attachments, or
   instructions that force repeated tool calls for my hypothesis.

6. Extend shared verifier helpers as needed for the new schemas and
   reports. Preserve the original-five corrections and the task's
   existing SQL answer contract.

7. Compute expected report rows independently in Python from the
   original case inputs. Do not paste fixed expected result rows,
   use the agent's modified workspace as the source of truth, or use
   a model to judge answers.

   Provide the benchmark-required EXPECTED answer through appropriate
   shared solver/reference-query helpers, and validate it using the
   same judging path used for submitted answers.

8. Do not invent business rules for situations my prompts do not define.
   Build consistent inputs with clear schemas and valid records.
   Resolve ordinary schema and naming choices yourself. Ask only if a
   genuine ambiguity would change the requested result.

EXISTING VERIFIER DECISIONS

Do not add the proposed 60-second processor-time limit or another
clock-based limit. Retain the existing deterministic execution safeguards.

Resolve the known code-fence mismatch: the skill says the query inside
the answer block has no code fence, so the verifier should enforce that
rule. Keep free explanatory text outside the answer block allowed.
Use focused validation for this correction.

Continue accepting legitimate WITH queries, leading SQL comments, and
other valid read-only alternatives allowed by the task.

Check that legitimate solutions to the new cases fit the current
resource safeguards, including the 1,000-byte value/row limit. Do not
start another broad stress-testing campaign.

CASE-SPECIFIC IMPLEMENTATION REQUIREMENTS

006:
- Represent exactly three positions, each with two candidates.
- Use a clear registration state and at most one recorded selection
  per voter and position.
- Include other voters so ignoring the filter for voter 1042 gives
  a wrong result.
- Cover a confirmed voter with an unanswered position, a confirmed
  voter with no selections, and an unconfirmed voter.
- Unanswered selections are SQL NULL, not zero or the string "NULL".
- Do not turn this into an election tally.

007:
- Store tool purchases and labor payments as separate records linked
  to jobs, with integer-cent amounts and a clear paid status.
- Include a job with multiple records in both categories, legitimate
  records with equal amounts, unpaid labor, jobs with only one expense
  category, and a job with no expenses.
- Count every recorded tool purchase, and only labor payments marked
  as paid.
- Do not use distinct monetary amounts as a substitute for counting
  distinct transactions.

008:
- Use valid timestamps in one consistent time convention.
- Compute expected durations precisely from the stored timestamps.
- Cover exactly 15 minutes, just over 15 minutes, exactly 30 minutes,
  and just over 30 minutes.
- Include non-completed deliveries and completed deliveries missing
  a timestamp, which the query must exclude.
- Do not introduce malformed timestamps or negative delivery durations
  that would require an unstated handling rule.
- Ensure the expected calculation itself does not introduce rounding
  or floating-point errors at the fee boundaries.

009:
- Supply both database versions with compatible relevant table and
  column names.
- One visit record represents one visit.
- Run the same submitted query independently against each original
  database and compute the expected result for each database separately.
- Do not require ATTACH or a cross-database join.
- Cover the start of September, visits late on September 30, October 1,
  locations with visits only outside September, and locations with
  no visits.
- Both database versions must contribute to validation; do not check
  only the newer version.

010:
- Use unique numerical booking IDs, valid positive-duration booking
  intervals, consistent timestamps, and clear cancellation status.
- Cover ordinary overlaps, one booking contained within another,
  identical intervals for distinct bookings, back-to-back bookings,
  simultaneous bookings in different rooms, and cancelled bookings.
- Require the smaller numerical booking ID first within each pair.
- Keep overall output row order free, as the shared skill allows.

OFFLINE VALIDATION

Use the benchmark's own loading and judging functions where applicable.

For each new case:
- Confirm its prompt matches the approved paragraph exactly.
- Confirm every attachment exists and is available in the workspace.
- Confirm the reference query passes.
- Confirm the supplied broken query fails on a relevant supplied
  database. For 009, it may work on the older version but must expose
  the stated defect on the newer version.
- Check legitimate alternative queries where relevant.
- Check plausible incorrect queries and the important boundaries
  described above.
- Check missing, malformed, and format-invalid answers.
- Demonstrate that changing relevant original input records changes
  the expected result appropriately, using temporary copies.
- Keep any extra test databases consistent with the stated schema
  and business rules.

The official checker accepts exactly 001–005. The final-project
announcement explicitly expects its case-count failure after adding
006–010. Do not alter the benchmark checker to make ten cases pass.

After shared-code changes, check the original five again in an isolated
temporary copy. Validate the new cases through the benchmark's verifier
machinery and the authoring checklist without renumbering or removing
cases in the working checkout.

Run Ruff on the SQL task and git diff --check.

Preserve this implementation request, validation evidence, and a concise
record of decisions in a new directory under:
~/comp580-report-evidence/sql-query-repair/

Keep development notes and validation logs outside the hashed task
directory. Preserve earlier evidence.

STOPPING POINT

Complete the authorized implementation and offline validation.
Do not stop merely to ask permission for routine implementation choices.

Do not run a benchmark pilot, sweep, or other benchmark model call.
Do not change the other four tasks or any harness.
Do not commit, push, open a pull request, or declare the task frozen.

When finished, report:
- Files added or changed.
- The final attachment list for each new case.
- The planted query defect in each case.
- Validation results and any remaining concrete limitations.
- Confirmation that the approved new prompt paragraphs are unchanged.
- Confirmation that original cases 001–005's prompts and attachments
  are unchanged.
- The new SQL task hash and the other four task hashes.
- Where the implementation request and evidence were saved.

APPROVED CASE PROMPTS

Case 006 – Voting Ballot

Our student council election has three positions, each with two candidates. The attached query is supposed to retrieve the completed ballot for voter 1042, but it leaves out positions where the voter did not select a candidate. Could you fix the query using the attached SQLite database? The report should include one row for each position, with the columns position_id, position_name, and selected_candidate_id. Leave the selected candidate ID as NULL for unanswered positions. If the voter's registration is unconfirmed, the query should return no rows.

Case 007 – Tools and Paid Labor

I'm reviewing our contractor expenses, and the attached query appears to be omitting some costs while overstating others. Could you correct it using the attached database? I need one row per job showing the total cost of tool purchases, paid labor, and their combined cost. Count every recorded tool purchase and every labor payment marked as paid. Include all jobs, even those with no recorded expenses, and use zero for any missing expense category. The report should contain job_id, tool_cost_cents, labor_cost_cents, and total_cost_cents.

Case 008 – Delivery Charges

Our food delivery service has been calculating delivery fees incorrectly. Can you repair the attached query using the delivery records in the SQLite database? We charge 299 cents for deliveries taking 15 minutes or less, 499 cents for deliveries taking more than 15 minutes but no more than 30 minutes, and 699 cents for deliveries taking longer than 30 minutes. Measure the exact elapsed time from pickup to delivery without rounding partial minutes. Include only completed deliveries with both timestamps recorded. The report should return one row per delivery with the columns delivery_id and delivery_fee_cents.

Case 009 – Database Compatibility

Our monthly visitor report stopped working correctly after a database update. The older database stores visit dates without times, while the newer version includes the time of each visit. The current query misses some visits on the last day of the month. I've attached the query and both SQLite database versions. Could you provide one corrected query that works when run independently against either database? The report should count every visit from September 1 through September 30, 2026, inclusive, grouped by location. Include locations with no visits during that period, showing a count of zero. The required columns are location_id, location_name, and visit_count.

Case 010 – Scheduling Conflicts

Our room booking system is reporting duplicate scheduling conflicts and occasionally flagging back-to-back reservations. Could you fix the attached query using the booking database? Two distinct bookings conflict when they reserve the same room for overlapping periods of time. A booking that ends exactly when another begins is allowed. Exclude cancelled bookings and check all remaining bookings in the database. Report each conflicting pair exactly once, placing the smaller numerical booking ID first. The required columns are room_id, booking_id_1, and booking_id_2.
````
