# Benchmark update: tasks rewritten (course staff)

Hi everyone,

Since our last announcement we have rebuilt the student benchmark, and this message replaces that one. The goal is the same: a common, verifiable benchmark on which you can evaluate your agent or harness. What changed is how strict the tasks are. Every task now reads like a request a real person would send, with the files they would really have, and every answer is checked by code. To get there, some submissions were rewritten, some were dropped, and where several tasks were look-alikes we kept only the unique ones.

A few things to know up front:

- Task contributions are now due December 15, 11:59 p.m. CT, the same day as the final report.
- We will share Codex baseline results and an updated paper soon.
- The `outputs.zip` we shared earlier no longer matches the benchmark, so please don't compare against it.

1. Get the current benchmark

Pull the latest `student-benchmark` branch into your fork and follow its README to install:

https://github.com/RUSH-LAB/nanoagent/tree/student-benchmark

Put your OpenRouter key in a file named `.env` at the top of the repo. Everything runs through OpenRouter. It works on Mac and Linux, and on Windows through WSL2; the README explains the Windows setup.

2. Find your task

If your submission was kept, it is in `tasks/` under the same name. It may look different from what you sent: a file may have become part of the message, or a case may have been redone so that a common mistake changes its answer. Read the whole task to make sure it still does what you meant. Running `./run.sh review` builds a small website where you can browse every task's prompts and expected answers.

If your submission was dropped, it is listed below by reason. Drops are final. The full reason for each is in `submissions/invalid.json`.

- Duplicate of another task: `anixter-flight-policy`, `caltrans-flight-policy`, `carters-flight-policy`, `ce52-fragmented-file-reconstructor`, `ce52-grid-game-replay-validator`, `ce52-subtitle-gap-planner`, `chess-best-move`, `city-weather`, `enisa-flight-policy`, `eu-rail-flight-policy`, `fedex-office-flight-policy`, `georgia-sao-flight-policy`, `goodman-networks-flight-policy`, `hillrom-flight-policy`, `iucn-flight-policy`, `lsu-pm13-flight-policy`, `mate-in-n`, `miami-flight-policy`, `mississippi-flight-policy`, `njc-v328-flight-policy`, `oas-flight-policy`, `ontario-travel-flight-policy`, `opml-flight-policy`, `pharma-distributor-flight-booking`, `standex-flight-policy`, `thornton-tomasetti-flight-policy`, `uc-g28-flight-policy`, `ucf-flight-policy`, `vumc-flight-policy`
- No code computes the answer: `gitignore-decision-explainer`, `json-repairer`, `log-triage`, `mcq-grading`, `open-ended-rubric-grading`, `paraphrase-check`, `product-match`, `stat-pick`, `tool-index-selector`
- The answer changes over time: `citibike-nearby`, `etf-finder`, `houston-concerts`, `nasdaq-drops`, `pubmed-related-paper`, `top-ncbi-cite`
- Not made fair: `duplicate-question-triage`, `file-organizer`, `ledger-reconcile`, `lsh-similar-pairs`, `regex-infer`, `telecommunications-flight-booking`
- Not verifiable by design: `code-optimize`, `dep-upgrade`, `issue-repro`
- Needs an account: `cite-every-entry`, `connect-and-report`
- Not natural without a repository: `commit-semver-bump`, `git-bisect-forensics`
- Not a real request: `semver-lock-solver`, `sportsbrief-changes`
- Runs the agent's code: `mbpp-verified-solver`

A duplicate is a task with the same job and rules as one already in the benchmark, only with another organization's names or numbers; its reason names the task that covers it. If your task was dropped, you are welcome to contribute a new one in its place.

If you can't find your submission in either place, contact the course staff with its original name and repository link.

3. Revise or add a task

Open the repo in Claude Code and type `/write-task <name>`, with your task's name. It explains every rule a task must follow and checks your task as you go. In short, a task should be a natural request from a real person, with real files, whose answer code can check. Before you open a pull request, your task must pass:

    ./run.sh check task=<name>

4. Evaluate your agent or harness

If you want to evaluate another harness or your own modified agent, add it in your fork so it runs through the same benchmark commands; the README shows how. You don't need the Rush Lab app for this or for Task 0 of the final project. Running from your own terminal is fine. The final report's format and how to submit it are in a separate announcement.

You are welcome to try other models. Within each comparison, keep the model, the cases and the settings the same.

5. Submit a pull request

Open a pull request against the `student-benchmark` branch. Include:

- Your name or your group members' names, and the affected task names.
- A brief description of what you changed and why.
- The settings needed to reproduce your runs.
- A short comparison with the reference harnesses on the same model.
- A download link to your outputs if they are too large to include.

Please contact the course staff if you need help.

Best,
Course Staff
