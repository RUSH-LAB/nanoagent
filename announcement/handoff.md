# Completing the final project end to end with a coding agent (course staff)

A coding agent such as Claude Code can do most of the final project for you: find and fix your tasks, run the experiments, build your idea as a harness, and write the report. This page tells you how to start it, and tells the agent what to do.

**A human must verify everything before you submit.** The agent can make mistakes. Before anything goes to Canvas or into a pull request, a person on your team must read and check all of it and make sure it is logical and makes sense. The checklist is at the end of this page.

## For you

1. Fork https://github.com/RUSH-LAB/nanoagent with its `student-benchmark` branch, and clone your fork.
2. Install it with `bash install.sh`, and put your OpenRouter key in `.env` (step 1 of the announcement has the details).
3. Open the folder in Claude Code, or another coding agent.
4. Paste the prompt below, with the blanks filled in.
5. Verify everything, using the checklist at the end of this page.
6. Submit: the report PDF on Canvas, and the pull request.

```text
Read README.md, announcement/final-project.md and announcement/handoff.md, then follow the part of handoff.md for the coding agent. My GitHub ID is <your GitHub ID>, and my team's NetIDs are <NetIDs>. My submitted tasks are <task names, or leave blank>. My idea is <your idea in a sentence, or leave blank>.
```

## Instructions for the coding agent

Follow these steps in order, and tell the student what you did after each one.

1. **Find the student's tasks.** Use the task names they gave. If they gave none, match their GitHub repositories to `submissions/`; the repo does not record which GitHub ID wrote which submission. Each one is either in `tasks/<name>/` or listed in `submissions/invalid.json` with its drop reason.
2. **Check and fix the tasks.** For each kept task, check it against the `/write-task` checklist and fix what fails, until `./run.sh check task=<name>` passes. This is a task contribution of its own, separate from the harness work.
3. **Choose five tasks** for the final project and write down why they are representative (report section 1).
4. **Task 0.** Run the reference harnesses on those five tasks on at least two models with `./run.sh sweep` (its `tasks`, `harnesses` and `models` lists). From each run's `result.json`, build one table per task, one row per model and harness: model, cached, input and output tokens, success or failure, where and why it failed, and latency.
5. **Build the idea** with `/write-harness <name>`: a variant of a provided harness if it adds tools or system-prompt instructions, a new harness if it changes how a harness works inside.
6. **Compare it with its baseline** on the same model and cases, with several repeats so the report can show how stable the results are (section 7).
7. **Write the report** as a PDF following the Final Report Format in `announcement/final-project.md`, sections 0 to 9. Take every number from the runs, and include a script that makes the main plot from the run folders.
8. **Prepare the pull request** as step 5 of the announcement describes, without opening it.
9. **Hand over the checklist** below, saying for each item where the student should look.

Rules:

- Never modify a task's prompts, expected answers or verifiers when benchmarking. A change belongs in the harness alone.
- Ask the student before spending more than the budget they gave you on model calls (ask for one before the first sweep), and before choosing an idea if they didn't give one.
- Never claim more than the data shows. Report failures and results that go against the idea.
- Stop before submitting: never upload to Canvas, and never open the pull request without the student's go.

## A human must verify everything before you submit

**Before submitting, a person on your team reads and checks all of it and makes sure it is logical and makes sense.** The team is responsible for everything submitted. Check that:

- every task change still does what you meant (read the task, or browse it with `./run.sh review`);
- the idea and hypothesis are your own and stated concretely (report section 3);
- the comparison is fair: the same model, the same cases, and the provided prompts, expected answers and verifiers unmodified (sections 5 and 8);
- every number in the report matches `./run.sh view` or the runs' `result.json`;
- the conclusions follow from the results (sections 8 and 9);
- the NetIDs of all team members are right.
