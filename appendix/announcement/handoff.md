# Completing the final project end to end with a coding agent (course staff)

A coding agent such as Claude Code can do most of the final project for you: find and fix your tasks, run the experiments, build your idea as a harness, and write the report. This page tells you how to start it, and tells the agent what to do.

**A human must verify everything before you submit.** The agent can make mistakes. The last section of this page says what to check, before anything goes to Canvas or into a pull request.

## For you

1. Get the benchmark, install it and add your OpenRouter key, as Step 1 of `appendix/announcement/final-project.md` says. On Windows, first set up WSL2 and Ubuntu as the README's "Windows (WSL2)" section says.
2. Open the folder in Claude Code, or another coding agent. On Windows, run it inside Ubuntu, in the checkout there (`~/student-benchmark`), not a copy in `C:\`.
3. Paste the prompt below, with the blanks filled in.
4. Verify everything, using the checklist at the end of this page.
5. Submit: the report PDF on Canvas, and the pull requests.

```text
Read README.md, appendix/announcement/final-project.md and appendix/announcement/handoff.md, then follow the "Instructions for the coding agent" in handoff.md. My GitHub ID is <your GitHub ID>, and my team's NetIDs are <NetIDs>. My submitted tasks are <task names, or leave blank>. My idea is <your idea in a sentence, or leave blank>.
```

## Instructions for the coding agent

Follow these steps in order, and tell the student what you did after each one.

1. **Find the student's tasks.** Use the task names they gave. If they gave none, find the submissions whose repository in `appendix/stale/submissions/sources.json` is under their GitHub ID, and confirm the list with the student. Each one is in `tasks/<category>/<name>/`, listed in `appendix/stale/submissions/invalid.json` with its drop reason, or listed in `appendix/stale/submissions/duplicates.json` as a duplicate, credited under the kept task it names and counted toward the student's 5 tasks.
2. **Fix, extend and pilot the tasks**, as Step 3 of `appendix/announcement/final-project.md` says. For each kept task, check it against the `/write-task` checklist, including that each verifier reads its case's starting files rather than a pasted copy of their data (`./run.sh check` can't tell), and fix what fails until `./run.sh check task=<name>` passes. Then add the student's 5 use cases, `006` to `010`. Make sure the student has 5 tasks of their own: if fewer than 5 were kept, write new ones with `/write-task`, each with 10 use cases. Pilot each task with Codex on the default model; if its average tool calls per case is 2 or fewer, revise it once and pilot it again, and if it is still easy, say so in report section 1. This is a task contribution of its own, separate from the harness work, and it comes before any other run, so that every run uses the final tasks.
3. **The report's tasks** are each team member's own 5 from step 2 (a team of three has 15). Write down why they are representative (report section 1).
4. **Task 0.** Run the reference harnesses on those tasks on at least two models (Step 4 of `appendix/announcement/final-project.md` says how to add a model), with `./run.sh sweep 'tasks=[<your tasks>]' 'models=[<models>]'`. Build one table per task with the measurements report section 0 lists: one row per model and harness, giving the mean of each measurement over its runs and the runs right (such as 8/10), and below the table every failed run with the verifier's reason or the harness's error.
5. **Build the idea** with `/write-harness <name>`, as Step 4 of `appendix/announcement/final-project.md` describes.
6. **Compare it with its baseline** on the same model and cases, with the sweep's `repeats` set to 3 or more so the report can show how stable the results are (report section 7).
7. **Write the report** as a PDF following the Final Report Format in `appendix/announcement/final-project.md`, report sections 0 to 9, with the report template that the announcement's Final project section describes, so that every number and the main plot come from the runs. In report section 2, describe each verifier as provided, and include prompts only for the verifiers you wrote or changed.
8. **Prepare the pull requests** as Step 5 of `appendix/announcement/final-project.md` describes, each from a branch of the student's fork of the benchmark repository (in their own GitHub account, `origin` in Step 1's setup) against `student-benchmark` of RUSH-LAB/nanoagent: one with the task fixes of step 2, if there are any, and one with the harness, its comparison and `reports/<NetID>/`.
9. **Hand over the checklist** below, saying for each item where the student should look.

Rules:

- Pull the latest `student-benchmark` from the course repository (`upstream`) into the student's branch before each step that runs or submits anything (each sweep, the report, the pull requests), rerun `bash install.sh` after it, and say what the update changed, including whether it changed the benchmark's version, which retires the runs made before it.
- On Windows, run every command in the Ubuntu checkout. If you run on Windows rather than inside Ubuntu, send each command through `wsl -d Ubuntu -- bash <script>`: PowerShell rewrites `$`, quotes and parentheses in an inline `bash -c '...'`, so write each command to a script file and run that file. Copy back to Windows any file the student wants there.
- After step 2, never modify a task's prompts, expected answers or verifiers. A change to improve results belongs in the harness alone.
- Ask the student before spending more than the budget they gave you on model calls (ask for one before the first sweep, the pilot in step 2), and before choosing an idea if they didn't give one.
- Never claim more than the data shows. Report failures and results that go against the idea. A run that ended in an error (a 429 from the provider, say) counts as a failure and is reported as one, with its error.
- Stop before submitting: never upload to Canvas, never push anywhere but the student's fork of the benchmark repository, and never push or open a pull request without the student's go.

## A human must verify everything before you submit

**Before submitting, a person on your team reads and checks all of it and makes sure it is logical and makes sense.** The team is responsible for everything submitted. Check that:

- every task change still does what you meant (read the task, or browse it with `./run.sh review`);
- the idea and hypothesis are your own and stated concretely (report section 3);
- the comparison is fair: the same model, the same cases, and the provided prompts, expected answers and verifiers unmodified (report sections 5 and 8);
- every number in the report matches `./run.sh view` or the runs' `result.json`;
- the conclusions follow from the results (report sections 8 and 9);
- the NetIDs of all team members are right.
