# Review: the benchmark-review announcement against the current code

Checked against `student-benchmark` at 4201990e1 (benchmark version 0.6.2), today, December 7, 2026.

## Statements that are now wrong or outdated

1. "we are sharing the evaluation paper, benchmark code, and results from five reference harnesses"
   - Why it's wrong: there are no results for the current version. `outputs/` is empty, and no sweep has run at 0.6.2. The old results are from an earlier benchmark version, task set and model, and README says only runs of the current task code hash and benchmark version count.
   - Replacement: "There are no baseline results for the current version yet. Until we share them, run the reference harnesses yourself (`./run.sh sweep 'tasks=[<task>]'`)."

2. "Read the attached paper in full ... It explains the evaluation procedure, difficulty categories, efficiency metrics, and interpretation of the results."
   - Why it's wrong: the paper is stale. `research/paper/tables/numbers.tex` says 269 tasks, 305 cases, model `deepseek/deepseek-v4-flash-0731`, MaxParallel 16, pi 0.84.4 and 1,525 runs. The repo now has 220 tasks, 1,100 cases, `deepseek/deepseek-v4.1-flash-1017`, max_parallel 8 and pi 1.8.0 (`@earendil-works/pi-coding-agent`), with no runs. It was last changed December 5.
   - Replacement: "The paper describes an earlier version, so its tables and counts are out of date; the README is current." Or attach a regenerated [paper PDF].

3. "Download the attached outputs.zip containing the recorded baseline results." / "Extract outputs.zip ... Locate your tasks' runs across the five reference harnesses."
   - Why it's wrong: those runs are from retired versions, so they don't count and can't be compared with current runs.
   - Replacement: "Don't use outputs.zip. Run your task's pilot yourself, or wait for [LINK to outputs]."

4. "The converted benchmark tasks contain plain-English skills, use-case prompts, and programmatic verifiers."
   - Why it's outdated: still true, but every task has since been rewritten under stricter rules. Each has exactly 5 cases, natural prompts that never name the skill, a `## Output format` section, EXPECTED computed by code, and starting files in the form a person really has. The form may differ from what the student submitted.
   - Replacement: the "Find your task" and "Check your task" steps in the draft.

5. "If you cannot locate your task, contact the course staff"
   - Why it's incomplete: it doesn't say that 60 submissions were dropped. Each has a category and reason in `submissions/invalid.json`. Every submission is either `tasks/<same name>/` or an entry there.
   - Replacement: "If it's not in tasks/, look up its name in submissions/invalid.json. If it's in neither, contact staff."

6. "Determine each task's difficulty using the Codex CLI–based definition in Section 3 of the paper." / "Easy tasks: Please revise them ... Medium tasks: Revision is optional." / "confirm that they are no longer in the easy category" / "The resulting difficulty category for new or revised tasks."
   - Why it's wrong: there's no difficulty category in the code (`benchmark/` has none). README's rule now is that a pilot runs every case on every harness, and a task every harness solves in all 5 cases goes back for revision.
   - Replacement: "Pilot your task on all five harnesses. If every harness solves all 5 cases, revise it."

7. "Keep the task descriptions, use cases, expected answers, and verifiers consistent."
   - Why it's outdated: it's still right, but it's now concrete and partly checked by code. Expected answers must be computed by the verifier's code, never typed. Verifiers check only `## Output format`. `./run.sh check task=<t>` must pass.
   - Replacement: step 3 of the draft.

8. "Introduce substantive work rather than unnecessary steps intended only to increase the tool-call count."
   - Why it's outdated: still right, but the current rule is broader. A task must be a real person's request. No sentence or file may exist only to make the task work, and each plausible mistake must change the answer.
   - Replacement: the write-task summary in the draft.

9. "add the necessary integration in your fork. Ensure that it is compatible with the benchmark's command-line interface"
   - Why it's incomplete: it leaves out what integration now requires. Runs go through `./run.sh`, in a sandbox (macOS `sandbox-exec`, bubblewrap on Linux and in WSL2), through the model proxy, and a runner must relay every event kind its harness reports.
   - Replacement: step 5 of the draft.

10. "You may run evaluations in your own terminal. Using the RUSH Lab app is not required."
    - Why it needs a staff decision: this still holds for the benchmark, but the final-project announcement says "try the Rush Lab app ... with different LLMs" (Task 0). The benchmark now runs one model.
    - Replacement: an open decision (below), not a change.

11. "Submit a pull request"
    - Why it's incomplete: it doesn't say where.
    - Replacement: "a pull request against `student-benchmark` of RUSH-LAB/nanoagent that passes `./run.sh check task=<t>`."

12. "Please submit new or revised benchmark tasks before Monday, December 7"
    - Why it's outdated: that's today, and the tasks changed under students since then.
    - Replacement: [DATE].

## Open decisions for staff

1. The new deadline for task contributions ([DATE]). The old one is today, December 7.
2. Whether baseline outputs for the current version (0.6.2, `deepseek/deepseek-v4.1-flash-1017`, five harnesses) will be shared, and when. None exist yet, since no full sweep has run.
3. Whether the paper will be updated before the announcement goes out. Its tables and counts are stale. Otherwise the announcement points to the README instead.
4. How the final project's Task 0 ("the Rush Lab app ... with different LLMs") fits the benchmark, which runs one model through `./run.sh`: in the app, with `./run.sh`, or either, and whether other models are allowed if each comparison keeps the model fixed.
5. Settled: students without a Mac run the benchmark on Linux, or on Windows through WSL2 (README, "Windows (WSL2)").
6. Whether students may appeal a drop in `submissions/invalid.json`. write-task calls the categories final for the job as submitted.
7. The signature (the old announcement was signed by Agniva).
