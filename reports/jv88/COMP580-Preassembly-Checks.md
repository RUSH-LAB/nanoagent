# COMP 580 · Assembly checks

James Vescovo · jv88 · December 14, 2026

This is the current checklist for the report package. It incorporates the completed JSON validation. The original experimental results and the recorded prompts are unchanged.

## 1. Task difficulty incorporated in Section 1

| Task | Final hash | Correct | Total tool calls | Mean per case | Difficulty |
|---|---|---:|---:|---:|---|
| SQL Query Repair | `40f48816` | 10/10 | 69 | 6.90 | Hard |
| Invoice Reconciliation | `7ad84bb8` | 10/10 | 43 | 4.30 | Hard |
| JSON Schema Migration | `e5c62a23` | 10/10 | 55 | 5.50 | Hard |
| Dependency Ordering | `98c847f4` | 10/10 | 39 | 3.90 | Medium |
| Log Failure Detection | `15d2a4c7` | 10/10 | 41 | 4.10 | Hard |

Each row uses one final Codex 0.167.0 result per case, 001–010, on DeepSeek V4.1 Flash through Nebius, benchmark 0.6.2. For each case, count `efficiency.tool_calls` in `result.json` and use `result.check.correct` for the verdict. The `Calls` macros in the existing generator count model requests. They cannot substitute for this measure. Failed tool executions count as recorded.

| Task | 001 | 002 | 003 | 004 | 005 | 006 | 007 | 008 | 009 | 010 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SQL Query Repair | 7 | 6 | 6 | 8 | 8 | 6 | 7 | 8 | 7 | 6 |
| Invoice Reconciliation | 4 | 4 | 4 | 4 | 4 | 4 | 5 | 5 | 5 | 4 |
| JSON Schema Migration | 5 | 4 | 5 | 7 | 5 | 7 | 5 | 5 | 6 | 6 |
| Dependency Ordering | 3 | 3 | 3 | 5 | 4 | 4 | 3 | 3 | 6 | 5 |
| Log Failure Detection | 4 | 3 | 3 | 4 | 3 | 4 | 4 | 5 | 7 | 4 |

The five tasks account for 247 tool calls in 50 cases. A mean above two and at most four is medium. A mean above four is hard. The pilot records match the 50 Codex entries in Task 0 on task, case, hash, start time, outcome and tool calls. The prompts also match the final case files. The source archives are `COMP580-Section2-Final-Evidence.zip` and `COMP580-Harness-Comparison-Evidence-v2.zip`.

## 2. Reproduction and submission

[REPRODUCTION.md](REPRODUCTION.md) contains the version and provider settings, the added Qwen configuration, the Hermes correction, the equivalent Pi baseline command, the four smoke commands in recorded order and the three serial sweeps. The 50 shared runs, four smoke runs and 396 further results account for the 450 comparison runs. Section 0 gives an equivalent Invoice and JSON pilot command based on the recorded execution times, because the original command was not recovered.

For local verification, the original comparison inventory is `07-comparison-results/COMPARISON-RECORDS.csv`. The corresponding pass logs are under `07-comparison-results/run/` and the smoke launch script is `06-smoke-runs/run/four_runs.sh` in the private evidence. Keep raw runs out of Git.

Before submission, follow the course handoff for the upstream update, installation and verification of run eligibility. Confirm the public task and harness commit IDs, upstream links, benchmark version, and both pull request diffs against `RUSH-LAB/nanoagent:student-benchmark`. Keep the task changes in one pull request. Put the harnesses, comparison, configuration and Hermes recording change with `reports/jv88/` in the other. In each pull request, name James Vescovo, the affected tasks, what changed and why. Include the appropriate commands, settings and baseline comparison. Share sanitized outputs only if separately authorized.

## 3. JSON validation completed after the experiments

Section 2.2 now describes the December 14 offline rerun against `e5c62a23`. The evidence records 38 task files compared with `4eaa0e3b`. Of these, 33 matched byte for byte. Only the prompt field of cases 006–010 changed. The skill, starting files, verifiers, environment and expected answers were unchanged.

| Procedure | Result | Interpretation |
|---|---|---|
| Unchanged suite with the earlier wording | 729/734 | The five exact-text comparisons still expected the longer prompts. All other checks passed. |
| Same validation script using the final prompt reference | 734/734 | Only the copied reference wording file changed. The sealed Codex pilot records supplied the final wording. |
| Official course checker on 001–005 | Passed | Standard case numbers. |
| Course checker with adapted selection on 006–010 | Passed | Only the expected case numbers changed in memory. |
| Official course checker on all ten together | Rejected | The checker expects exactly five cases. This was the only objection. |

Each suite run evaluated 4,136 answers. The two runs exercised the same checks. The reference for each of the five revised prompts agreed with all 18 recorded runs at the final hash. No verifier defect surfaced. These results document the post-experiment rerun. They do not establish that a rerun took place during development.

Claude Code saved the new evidence under `json-schema-migration/2026-12-14-final-hash-validation/` in the private evidence collection. See its `README.md` and the three top-level results in `course-checks/`. The first attempt ran out of temporary space. A later attempt had a cache-copy error. Neither attempt was used. The rerun is documented here from the completed validation summary and the supplied transcript. Its private files are separate from this ZIP.

## 4. Development prompt index

The diagram and all 22 distinct development messages are included. The text around them records that the final prompts were shortened to remove skill instructions. No separate request for that edit appears in the recovered messages. The record leaves open whether the edit was made by hand. The separate historical claim about 368 checks still lacks raw output and is excluded from the validation totals.

Section 2.4 links to `reports/jv88/verifier-prompts/README.md` at commit `b00a57613780f10dd6a366fa5326fc8c5156190d`, in both the Markdown and LaTeX source. Once the harness branch is pushed, confirm access to the index, all five task records and the diagram, and test the hyperlink in the rebuilt PDF.

## 5. Research contribution

Section 3 retains the research question, hypothesis, attribution and two-paragraph structure. Its new sentence identifies the comparison of a shared instruction with and without the tool. This measures the additional effect of offering the tool under that instruction. No condition offered the tool on its own.

## 6. Review before submission

Check the five tasks, the hypothesis and attribution, all reported values, the comparison conditions, the limits on the conclusions, the final hyperlinks and NetID `jv88`. Keep the 500 Task 0 and 450 comparison memberships separate. Only the approved final PDF goes to Canvas. This package records no publication or submission.
