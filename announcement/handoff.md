# Completing the final project end to end with a coding agent (course staff)

A coding agent such as Claude Code can do most of the final project for you: find and fix your tasks, run the experiments, build your idea as a harness, and write the report. This page tells you how to start it, and tells the agent what to do.

**A human must verify everything before you submit.** The agent can make mistakes. The last section of this page says what to check, before anything goes to Canvas or into a pull request.

## For you

1. Get the benchmark, install it and add your OpenRouter key, as Step 1 of `announcement/final-project.md` says. On Windows, first set up WSL2 and Ubuntu as the next section says.
2. Open the folder in Claude Code, or another coding agent. On Windows, open the checkout in Ubuntu (`~/student-benchmark`), not a copy in `C:\`.
3. Paste the prompt below, with the blanks filled in.
4. Verify everything, using the checklist at the end of this page.
5. Submit: the report PDF on Canvas, and the pull request.

```text
Read README.md, announcement/final-project.md and announcement/handoff.md, then follow the "Instructions for the coding agent" in handoff.md. My GitHub ID is <your GitHub ID>, and my team's NetIDs are <NetIDs>. My submitted tasks are <task names, or leave blank>. My idea is <your idea in a sentence, or leave blank>.
```

## Setting up on Windows

The benchmark runs every harness in a Linux sandbox (bubblewrap), so on Windows it runs in Ubuntu under WSL2, never in PowerShell or Git Bash. Once:

1. **Install WSL2 and Ubuntu.** In PowerShell as administrator: `wsl --install -d Ubuntu`. Restart Windows when it asks. After the restart, check with `wsl -l -v`: Ubuntu must be listed with VERSION 2. If no distribution is listed, run `wsl --install -d Ubuntu` again; if it says VERSION 1, run `wsl --set-version Ubuntu 2`.
2. **Create your Linux user.** Open Ubuntu from the Start menu once, and pick a username and password when it asks. Everything after this runs as that user, never as root: a setup done as root puts the tools and the checkout in `/root`, where your user can't find them.
3. **Install the system packages.** In Ubuntu:

   ```bash
   sudo apt update && sudo apt install -y bubblewrap git curl build-essential
   ```

4. **Install Node and uv at the versions the repo pins** (Node 26.12.1, uv 0.13.10), then open a new Ubuntu window so they are on your PATH:

   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
   source ~/.nvm/nvm.sh && nvm install 26.12.1
   curl -LsSf https://astral.sh/uv/0.13.10/install.sh | sh
   ```

5. **Clone your fork into Linux's home**, not `/mnt/c`, which is slow and breaks the sandbox's paths. Your fork is the one Step 1 of `announcement/final-project.md` has you make, and your tasks, harness and runs go on a branch of it, for your pull request against `student-benchmark`. A fork usually copies only the default branch, so take `student-benchmark` from the course repository, `upstream`, which is also how you pull its later updates:

   ```bash
   git clone https://github.com/<your GitHub ID>/nanoagent.git ~/student-benchmark
   cd ~/student-benchmark
   git remote add upstream https://github.com/RUSH-LAB/nanoagent.git
   git fetch upstream student-benchmark
   git switch -c student-benchmark upstream/student-benchmark
   echo 'OPENROUTER_API_KEY=<your key>' > .env
   bash install.sh
   ```

   If `install.sh` says AppArmor refuses the sandbox its namespaces, run the `sysctl` command it prints and run it again.
6. **Check it works:** `./run.sh check task=<any task in tasks/>` must end with "passes every check".

From then on, run every `./run.sh` command in Ubuntu, from `~/student-benchmark`. `./run.sh view` prints a URL your Windows browser opens directly. You can open the folder from Windows as `\\wsl$\Ubuntu\home\<user>\student-benchmark`, or with VS Code's WSL extension, but run the benchmark and the coding agent inside Ubuntu.

A coding agent running on Windows rather than inside Ubuntu sends each command through `wsl -d Ubuntu -- bash <script>`. PowerShell rewrites `$`, quotes and parentheses in an inline `bash -c '...'`, so the agent writes each command to a script file and runs that file. It works in the Linux checkout, and copies back to Windows any file the student wants there.

## Instructions for the coding agent

Follow these steps in order, and tell the student what you did after each one.

1. **Find the student's tasks.** Use the task names they gave. If they gave none, find the submissions whose repository in `submissions/sources.json` is under their GitHub ID, and confirm the list with the student. Each one is either in `tasks/<name>/` or listed in `submissions/invalid.json` with its drop reason.
2. **Check and fix the tasks.** For each kept task, check it against the `/write-task` checklist, including that each verifier reads its case's starting files rather than a pasted copy of their data (`./run.sh check` can't tell), and fix what fails, until `./run.sh check task=<name>` passes. Then pilot only the tasks you changed or added, on the default model, as Step 3 of the announcement says. If every harness solves all 5 cases, revise the task once and pilot it again; if every harness still solves them, keep it as it is, move on, and say so in report section 1. This is a task contribution of its own, separate from the harness work, and it comes before any run, so that every run uses the fixed tasks.
3. **Choose five tasks** for the final project and write down why they are representative (report section 1).
4. **Task 0.** Run the reference harnesses on those five tasks on at least two models (Step 4 of `announcement/final-project.md` says how to add a model), with `./run.sh sweep 'tasks=[<five tasks>]' 'models=[<models>]'`. Build one table per task with the measurements report section 0 lists: one row per model and harness, giving the mean of each measurement over its runs and the runs right (such as 4/5), and below the table every failed run with the verifier's reason or the harness's error.
5. **Build the idea** with `/write-harness <name>`, as Step 4 of `announcement/final-project.md` describes.
6. **Compare it with its baseline** on the same model and cases, with the sweep's `repeats` set to 3 or more so the report can show how stable the results are (report section 7).
7. **Write the report** as a PDF following the Final Report Format in `announcement/final-project.md`, report sections 0 to 9, with the report template that the announcement's Final project section describes, so that every number and the main plot come from the runs. In report section 2, describe each verifier as provided, and include prompts only for the verifiers you wrote or changed.
8. **Prepare the pull requests** as Step 5 of `announcement/final-project.md` describes, each from a branch of the student's fork of the benchmark repository (in their own GitHub account, `origin` in the setup above) against `student-benchmark` of RUSH-LAB/nanoagent: one with the task fixes of step 2, if there are any, and one with the harness, its comparison and `reports/<NetID>/`.
9. **Hand over the checklist** below, saying for each item where the student should look.

Rules:

- Pull the latest `student-benchmark` from the course repository (`upstream`) into the student's branch before each step that runs or submits anything (each sweep, the report, the pull requests), rerun `bash install.sh` after it, and say what the update changed, including whether it changed the benchmark's version, which retires the runs made before it.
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
