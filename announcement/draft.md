# Benchmark update: tasks rewritten, new rules, new run setup (course staff)

Hi everyone,

The student benchmark has changed a lot since our last announcement, and this one replaces it. The goal is the same: a common, verifiable benchmark on which you can evaluate your agent or harness. What changed is how strict the tasks are. Every task now has to look like a request a real person would send, with the files they would really have, and every answer has to be computed and checked by code. To get there, every submitted task has been rewritten under the new rules or dropped with a written reason.

What changed, in short:

- The benchmark now has 220 tasks. Each one is a plain-English skill, exactly 5 natural use cases, and one code verifier per case (1,100 cases in total).
- 60 submissions were dropped. Each is listed in `submissions/invalid.json` with its category and reason: duplicate of another task (29), no code computes the answer (9), the answer changes over time (6), not made fair (6), not verifiable by design (3), needs an account (2), not natural without a repository (2), not a real request (2), runs the agent's code (1).
- `old-versions/` and the `rewrite-old-task` skill are gone. The only way to write or fix a task is the project skill `/write-task <task>` (`.claude/skills/write-task/SKILL.md`).
- The runs changed too: version 0.6.2 of the benchmark, model `deepseek/deepseek-v4.1-flash-1017`, five harnesses (claude, codex, hermes, pi, dsh), and `./run.sh sweep` runs one case per run, up to 8 at once.
- **Baseline results for the current version will be shared later.** The outputs.zip we shared earlier comes from an older version: its tasks, model and settings no longer match, so don't use it for comparisons. We will run the five reference harnesses on the current version and share the results.
- **An updated paper will follow.** Until then, the README is the reference: the current paper's tables and counts describe the earlier version.

1. Pull the current branch

Update your fork to the latest `student-benchmark` branch and read its README:

https://github.com/RUSH-LAB/nanoagent/tree/student-benchmark

Then run `bash install.sh`, which installs the exact harness, Node, Python and uv versions from the lock files. Put your OpenRouter key in `.env` as `OPENROUTER_API_KEY=...`. `./run.sh` reads it, and it needs the key even for `check`. Runs work on macOS and Linux, and on Windows through WSL2 (see the README's "Windows (WSL2)" section).

2. Find your task, or the reason it was dropped

Your original submission is still in `submissions/<name>/`. Every submission is in exactly one of two places:

- `tasks/<name>/`, a task with the same name that was rewritten under the new rules. Its form may be different from what you submitted. For example, data you put in a file may now be said in the prompt, a JSON export may be replaced by the file a person really has, or a case may be redone so that a plausible mistake changes its answer. Read the whole task: the skill, all 5 prompts, the starting files and the verifiers. `./run.sh review` writes a browsable site of every task, with each case's prompt, files and expected answer, without calling a model.
- `submissions/invalid.json`, an entry under your submission's name with its category and the reason it was dropped. Drops are final.

These 60 submissions were dropped. If yours is listed, its full reason is in `submissions/invalid.json`:

| Submission | Reason |
|---|---|
| anixter-flight-policy | duplicate of another task |
| caltrans-flight-policy | duplicate of another task |
| carters-flight-policy | duplicate of another task |
| ce52-fragmented-file-reconstructor | duplicate of another task |
| ce52-grid-game-replay-validator | duplicate of another task |
| ce52-subtitle-gap-planner | duplicate of another task |
| chess-best-move | duplicate of another task |
| cite-every-entry | needs an account |
| citibike-nearby | the answer changes over time |
| city-weather | duplicate of another task |
| code-optimize | not verifiable by design |
| commit-semver-bump | not natural without a repository |
| connect-and-report | needs an account |
| dep-upgrade | not verifiable by design |
| duplicate-question-triage | not made fair |
| enisa-flight-policy | duplicate of another task |
| etf-finder | the answer changes over time |
| eu-rail-flight-policy | duplicate of another task |
| fedex-office-flight-policy | duplicate of another task |
| file-organizer | not made fair |
| georgia-sao-flight-policy | duplicate of another task |
| git-bisect-forensics | not natural without a repository |
| gitignore-decision-explainer | no code computes the answer |
| goodman-networks-flight-policy | duplicate of another task |
| hillrom-flight-policy | duplicate of another task |
| houston-concerts | the answer changes over time |
| issue-repro | not verifiable by design |
| iucn-flight-policy | duplicate of another task |
| json-repairer | no code computes the answer |
| ledger-reconcile | not made fair |
| log-triage | no code computes the answer |
| lsh-similar-pairs | not made fair |
| lsu-pm13-flight-policy | duplicate of another task |
| mate-in-n | duplicate of another task |
| mbpp-verified-solver | runs the agent's code |
| mcq-grading | no code computes the answer |
| miami-flight-policy | duplicate of another task |
| mississippi-flight-policy | duplicate of another task |
| nasdaq-drops | the answer changes over time |
| njc-v328-flight-policy | duplicate of another task |
| oas-flight-policy | duplicate of another task |
| ontario-travel-flight-policy | duplicate of another task |
| open-ended-rubric-grading | no code computes the answer |
| opml-flight-policy | duplicate of another task |
| paraphrase-check | no code computes the answer |
| pharma-distributor-flight-booking | duplicate of another task |
| product-match | no code computes the answer |
| pubmed-related-paper | the answer changes over time |
| regex-infer | not made fair |
| semver-lock-solver | not a real request |
| sportsbrief-changes | not a real request |
| standex-flight-policy | duplicate of another task |
| stat-pick | no code computes the answer |
| telecommunications-flight-booking | not made fair |
| thornton-tomasetti-flight-policy | duplicate of another task |
| tool-index-selector | no code computes the answer |
| top-ncbi-cite | the answer changes over time |
| uc-g28-flight-policy | duplicate of another task |
| ucf-flight-policy | duplicate of another task |
| vumc-flight-policy | duplicate of another task |

"Duplicate of another task" means a look-alike: the same job and rules as a task already in the benchmark, with another organization's names or numbers. Of look-alikes we keep only the unique ones, and the reason names the task that covers yours.

You may still contribute a new task in its place (step 3).

If you can't find your submission in either place, contact the course staff with its original name and repository link.

3. Check your task against the current rules

Check that the rewritten task still does what you meant, under the rules every task follows (see write-task):

- The skill reads like instructions a person writes for a colleague: general, with no case data or answers, and with every rule that decides the answer (rounding, ties, order, edge cases).
- The skill has a section headed exactly `## Output format`. It says exactly what goes in the final reply's `<answer> ... </answer>` block and which workspace files must exist or must not change. The verifiers check that section and nothing else.
- Each prompt is a natural message a real person would send, in plain language. It never mentions the skill and never restates a rule the skill decides. What the person would simply say, such as names to watch or a date, is in the message, not in a file made for the task. Starting files are what the person actually has, in the form they have it.
- No prompt is generated from a template: each is written by hand as its own person in their own situation. Starting files hold real or realistic data, never seeded random filler.
- The 5 cases differ in substance: a typical case, edge cases, and at least one case decided by an easy-to-overlook rule of the skill.
- Each verifier computes EXPECTED with code from the case's original input. There is no LLM judge and no hand-typed answer, and verifiers are deterministic.
- No prompt says today's date. A case whose answer depends on the date uses `"dates": "relative"`: its dates are placeholders filled in for the day of the run, so the answer is the same whenever it runs. Work events in those cases (a meeting, a flight, a deadline) land on ordinary weekdays. A few tasks query a live public service whose answer for that case is fixed (a past date, a published record). Those cases list the service's hosts in `"hosts"`.

To propose a change, edit `tasks/<name>/` in your fork, ideally with Claude Code and `/write-task <name>`. Then make sure it passes:

    ./run.sh check task=<name>

This checks the layout, the skill's frontmatter and `## Output format`, the environment, ruff, and the prompts, and runs every verifier, all without calling a model. Read the rest of write-task's checklist yourself; `check` can't test whether a prompt is natural.

You may also add a new task the same way, if it is a job a real person needs done and none of the drop categories applies.

4. Run baselines yourself

A pilot of one task runs all 5 of its cases on every harness:

    ./run.sh sweep 'tasks=[<name>]'

The sweep runs each case as its own run, up to 8 at once (`max_parallel` in `benchmark/sweep.yaml`). Before it starts, it checks that your key has enough credit for the runs in flight. A task that every harness solves in all 5 cases doesn't separate harnesses, so revise it. `./run.sh view` opens a dashboard of the finished runs. Each run's folder in `outputs/` holds `result.json`, `transcript.json`, `workspace/` and `raw/`. Only runs at the current task code hash and benchmark version count, so rerun after you change a task.

5. Evaluate your agent or harness

If you want to evaluate NanoAgent, another harness or your modified agent, add the integration in your fork so it runs through the same `./run.sh` interface and sandbox. Each harness's runner must relay every event kind its harness can report (see README, "A run").

You may evaluate other models too, not only `deepseek/deepseek-v4.1-flash-1017`. Within each comparison, keep the task version, cases, model and settings the same: compare your harness against the reference harnesses run on the same model and the same cases, at the same benchmark version.

6. Submit a pull request

Open a pull request against the `student-benchmark` branch of RUSH-LAB/nanoagent. Include:

- Your name or your group members' names, and the affected task names.
- What you changed and why, and confirmation that `./run.sh check task=<name>` passes.
- The settings needed to reproduce your runs, and a short comparison with the reference harnesses on the same model.
- A download link to your `outputs/` runs if they are too large to attach.

Task contributions are now due December 15, 11:59 p.m. CT, the same day as the final report.

7. Connection to the final project (report due December 15, 11:59 p.m. CT)

The final project announcement still applies. For the report:

- Choose your five tasks from the current `tasks/` folder.
- For Task Validation, describe the task's code verifier. Every task already verifies without an LLM call.
- For Baseline and Fair Comparisons, run the reference harnesses yourself on your five tasks, on the same model and version as your harness (step 4), until shared baselines are available.
- For Task 0, you don't have to use the Rush Lab app. Running the tasks with `./run.sh` from your own terminal is fine. Report the measurements Task 0 asks for, task by task.

Please contact the course staff if you need help.

Best,
Course Staff
