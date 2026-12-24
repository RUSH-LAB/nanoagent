# Benchmark update and final project (course staff)

Hi everyone,

Following Anshu’s announcement and our discussion in last Thursday’s class, we have rebuilt the student benchmark. The goal is the same: a common, verifiable benchmark on which you can evaluate your agent or harness. What changed is how strict the tasks are. Every task now reads like a request a real person would send, with the files they would really have, and every answer is checked by code. To get there, some submissions were rewritten, some were dropped, and where several tasks were look-alikes we kept only the unique ones.

A few things to know up front:

- Task contributions are now due December 15, 11:59 p.m. CT, the same day as the final report.
- Codex baseline results, one run of every case at the current benchmark version, are ready to download (about 500 MB), as shown below. An updated paper will follow soon.

To download the Codex baseline runs, run this at the top of your checkout (Step 1). It makes the `outputs/` folder, and `./run.sh view` shows the runs:

```bash
curl -L -o codex-outputs.zip 'https://www.dropbox.com/scl/fi/o7y9zivbzpni3cnvhpf9e/student-benchmark-codex-outputs-v0.6.2.zip?rlkey=zbcwc1c6muw952qjjtfasf5pn&dl=1'
unzip -q codex-outputs.zip
./run.sh view
```

The fastest way: let a coding agent do it end to end and you verify very carefully

`appendix/announcement/handoff.md` shows how to have a coding agent such as Claude Code complete the final project for you: find and fix your tasks, run the experiments, build your idea and write the report. **A human must verify everything before you submit.** That page ends with the checklist for it.

Step 1. Get the current benchmark

Everything you submit goes through your fork of the benchmark repository, in your own GitHub account. Make it with GitHub's "Fork" button on the course repository, https://github.com/RUSH-LAB/nanoagent.

The benchmark works on Mac and Linux, and on Windows through WSL2: on Windows, first set up Ubuntu as the README's "Windows (WSL2)" section says, and run everything below in Ubuntu. It needs git, Node 26.12.1 and uv 0.13.10 (uv brings the pinned Python); that section's `nvm` and `uv` commands install them on a Mac too.

A fork usually copies only the default branch, so clone your fork and take the `student-benchmark` branch from the course repository, which you add as the remote `upstream` (your fork is `origin`):

```bash
git clone https://github.com/<your GitHub ID>/nanoagent.git ~/student-benchmark
cd ~/student-benchmark
git remote add upstream https://github.com/RUSH-LAB/nanoagent.git
git fetch upstream student-benchmark
git switch -c student-benchmark upstream/student-benchmark
```

If you cloned the course repository earlier, point that checkout at your fork instead: `git remote rename origin upstream`, then `git remote add origin https://github.com/<your GitHub ID>/nanoagent.git`, then `git fetch upstream student-benchmark` and `git merge upstream/student-benchmark` on your branch.

Install the benchmark by running `bash install.sh` at the top of the repo. Then create a file named `.env` there with the line `OPENROUTER_API_KEY=<your key>`. Everything runs through OpenRouter.

Your work goes on branches of your fork, one for each pull request (Step 5), each made from `student-benchmark` with `git switch -c <branch>`. We keep updating the benchmark, so pull the latest `student-benchmark` from the course repository into your branch regularly, at least before each sweep and before you open your pull request: `git fetch upstream student-benchmark`, then `git merge upstream/student-benchmark`. Then run `bash install.sh` again, since an update can change the harnesses or the packages. If it changes the benchmark's version (`pyproject.toml`), your earlier runs no longer count and the next sweep makes them again.

Step 2. Find your task

We have already turned your original submissions in GitHub into tasks, each in `tasks/<category>/<name>/`, `<category>` the folder of its review in `feedback/`. Each task is a skill, plain-English instructions for the job, and 5 use cases (`001` to `005`) that course staff wrote as illustrations, each with a verifier: code that checks the answer.

If your submission was kept, it is in `tasks/` under the same name. It may look different from what you sent: a file may have become part of the message, or a case may have been redone so that a common mistake changes its answer. Read the whole task to make sure it still does what you meant. Running `./run.sh review` builds a small website, `outputs/review/index.html`, where you can browse every task's prompts and expected answers, with no model calls.

If your submission was dropped, it is listed below by reason. Drops are final. The full reason for each is in `appendix/stale/submissions/invalid.json`.

- No code computes the answer: `gitignore-decision-explainer`, `json-repairer`, `log-triage`, `mcq-grading`, `open-ended-rubric-grading`, `paraphrase-check`, `product-match`, `stat-pick`, `tool-index-selector`
- Not a real request: `bloom-memory-auditor`, `bpe-tokenize`, `browsing-retry-auditor`, `caption-writer`, `catalog-every-source`, `crossword-grid-numbering`, `duplicate-bridge-scorer`, `gap-backtest`, `semver-lock-solver`, `sportsbrief-changes`
- General coding exercise: `ce52-byte-fragment-rebuilder`, `ce52-dungeon-replay-checker`, `ce52-fragmented-file-reconstructor`, `ce52-grid-game-replay-validator`, `ce52-pixel-layer-compositor`, `concept-cooccurrence-query`, `container-stow-planner`, `context-trimmer`, `dead-end-escape-route`, `deadlock-doctor`, `dependency-order-analyzer`, `dependency-ordering`, `dns-zone-resolution-simulator`, `gapmap-benchmark-report`
- Not made fair: `duplicate-question-triage`, `file-organizer`, `ledger-reconcile`, `lsh-similar-pairs`, `regex-infer`, `telecommunications-flight-booking`
- The answer changes over time: `citibike-nearby`, `etf-finder`, `houston-concerts`, `nasdaq-drops`, `pubmed-related-paper`, `top-ncbi-cite`
- Not verifiable by design: `code-optimize`, `dep-upgrade`, `issue-repro`
- Needs an account: `cite-every-entry`, `connect-and-report`
- Not natural without a repository: `commit-semver-bump`, `git-bisect-forensics`
- Runs the agent's code: `avl-tree-operations`, `mbpp-verified-solver`

If your task was dropped, write a new one in its place (Step 3).

If your submission was a duplicate, it is listed below under the task it was merged into. A duplicate is a task with the same job and rules as one already in the benchmark, only with another organization's names or numbers. It is not a failure: it counts toward your 5 tasks, and the task it counts as is the kept task its reason names in `appendix/stale/submissions/duplicates.json`.

- Merged into `av-mystery-cipher`: `cipher-crack`
- Merged into `ce52-subtitle-timeline-repairer`: `ce52-subtitle-gap-planner`
- Merged into `chess-forced-mate`: `chess-best-move`, `mate-in-n`
- Merged into `defra-flight-policy`: `mississippi-flight-policy`
- Merged into `dollar-general-flight-policy`: `pharma-distributor-flight-booking`
- Merged into `fsd-africa-flight-policy`: `georgia-sao-flight-policy`, `hillrom-flight-policy`
- Merged into `idi-flight-policy`: `oas-flight-policy`
- Merged into `tamucc-flight-policy`: `opml-flight-policy`
- Merged into `uiowa-flight-policy`: `lsu-pm13-flight-policy`, `miami-flight-policy`, `thornton-tomasetti-flight-policy`, `uc-g28-flight-policy`
- Merged into `uk-dbt-flight-policy`: `anixter-flight-policy`, `caltrans-flight-policy`, `carters-flight-policy`, `enisa-flight-policy`, `eu-rail-flight-policy`, `fedex-office-flight-policy`, `goodman-networks-flight-policy`, `iucn-flight-policy`, `njc-v328-flight-policy`, `ontario-travel-flight-policy`, `standex-flight-policy`, `vumc-flight-policy`
- Merged into `vt-airfare-policy-booking`: `ucf-flight-policy`
- Merged into `weather-alert`: `city-weather`

If you can't find your submission in any of these places, contact the course staff with its original name and repository link.

Step 3. Revise or add a task

What you need to do:

- **Add 5 more use cases to each of your tasks** (`006` to `010`), so each task has 10. Your 5 differ in substance from ours and from each other, and follow the checklist below.
- **Have 5 tasks of your own, each at least medium.** Your submissions that we kept in `tasks/`, and your duplicates, count toward the 5. If fewer than 5 were kept, write new tasks, each with 10 use cases.
- **Task difficulty:** Measure the average number of tool calls across the task's 10 use cases using the reference Codex harness on the default model and settings:
  - **Easy:** Average ≤ 2 — revise.
  - **Medium:** 2 < average ≤ 4 — acceptable.
  - **Hard:** Average > 4 — acceptable.

Open the repo in Claude Code and type `/write-task <name>`, with your task's name (a new name for a new task). It explains every rule a task must follow and checks your task as you go. In short:

- The task is a real job someone needs done, and none of the drop reasons above applies to it.
- The skill reads like instructions you would write for a colleague. It states every rule that decides the answer, and it has an `## Output format` section that says exactly what the result looks like.
- Each prompt is a natural message a real person would send, written by hand and not from a template. It doesn't restate the skill's rules, and it has no file names or ids a person wouldn't type.
- The starting files are what that person really has, with real or realistic data.
- The cases differ in substance, and at least one of your 5 new ones turns on a rule that is easy to overlook.
- No answer changes over time. If a case uses a live service, that service gives a fixed answer.
- Each verifier computes the answer with code from the case's input, never with an LLM and never as a hand-typed answer. It reads the case's starting files itself, never a copy of their data pasted into the verifier, so editing a file changes the answer. It accepts every answer the skill allows, and it catches a run with one value changed.

Before you add your 5 use cases, run:

```bash
./run.sh check task=<name>
```

It checks the task's layout, skill, environment and first 5 use cases, and accepts exactly `001` to `005`, so it fails once `006` to `010` are in. Check your new cases by reading them against the checklist above, and with the pilot.

Then pilot the task with Codex: `./run.sh sweep 'tasks=[<name>]' 'harnesses=[codex]'` runs all 10 cases once, for a few cents. In `./run.sh view`, each run shows its `tool_calls`. Average them over the 10 runs: if the average is 2 or fewer, the task is easy, so revise it to need more real work and pilot it again.

The full checklist is section 6 of `.claude/skills/write-task/SKILL.md`.

Step 4. Evaluate your agent or harness

**When you benchmark a harness, the user prompts, the expected answers and the verifiers are fixed as provided, and you may not modify them. Your change must be in the harness alone.** Fixing or adding a task is a separate contribution, made through `/write-task` (Step 3) in its own pull request. Within a comparison, every harness runs on the same version of the tasks: if you change a task, run every harness you compare on it again.

To improve a harness or add your own, open the repo in Claude Code and type `/write-harness <name>`. The benchmark provides five harnesses, `claude`, `codex`, `hermes`, `pi` and `dsh`; the final project calls them the reference harnesses. There are two ways:

- Improve a provided harness by giving it extra tools or extra system-prompt instructions. You make one small folder, `harnesses/<name>/`, that names the harness it builds on and adds your tools. Each tool is a small program the harness starts and the model can call. This uses MCP, which all five harnesses support, and the skill has a calculator example to copy. Your version runs under its own name, so its results never mix with the original's, on the same model, sandbox and cases.
- Add a new harness: your own agent, or a fork of an existing one when you change how it works inside (its loop, memory or context handling). It must be a command-line program (CLI). You pin its version and write a short runner so the benchmark can start it and record what it does. The skill walks you through it with a small, complete example.

A big change to an existing harness, such as Codex, is made in your own fork of that harness's repository (for example your fork of github.com/openai/codex), in your GitHub account, separate from your fork of the benchmark. Your benchmark pull request (Step 5) pins that fork at an exact commit and adds its runner, so we can build and run exactly what you ran. A pull request to the harness's own project (to OpenAI's Codex, say) is a separate matter and not required: only the benchmark pull request counts for the course. Most ideas need no harness fork at all, since a prompt or a tool is the first way above.

Then compare it with its baseline, the harness it builds on (for a harness all your own, the reference harnesses), on the same tasks and model, for example `./run.sh sweep 'tasks=[<task>,<task>]' 'harnesses=[<baseline>,<name>]' repeats=3`, and look at both in `./run.sh view`. `repeats` is how many runs each case gets on each harness and model; several show how stable the results are (report section 7). A sweep makes only the runs still missing, so the runs you already have count.

The NanoAgent harness in the Rush Lab app was built for the formal task definitions of your original submissions (typed tools and plugins), so it doesn't fit the current benchmark, whose tasks are plain-text skills. If you want to use it, give it a command-line interface and add it as a new harness (`/write-harness`, the second way), and describe that work in report section 6, Harness Modifications. It also needs an offline formalization step: turning each task's text skill into NanoAgent's formal task definition, done once before the runs. Count the tokens and cost of that formalization and report them as part of the harness's cost. After it, run the same use cases with the same user prompts, and the verifiers we provide judge the results. Not using the NanoAgent harness is 100% fine.

**You don't need the Rush Lab app for this or for Task 0 of the final project.** Running from your own terminal is fine.

The benchmark comes set up for one model, `deepseek/deepseek-v4.1-flash-1017`, and you are welcome to try others. To add one, add its OpenRouter id to `Model` in `benchmark/run.py` and give it an entry under `models` in `benchmark/config.yaml`, with its provider, limits and prices from its OpenRouter page (the README says where each one is), then pass it in the sweep's `models` list. Each model has its own settings, so adding one never changes another model's runs. Within each comparison, keep the model, the cases and the settings the same.

Step 5. Submit a pull request

Push your branch to your fork (`git push -u origin <branch>`), and open a pull request from it against the `student-benchmark` branch of RUSH-LAB/nanoagent. Task fixes and new tasks (Step 3) go in one pull request, and your harness (Step 4) with its comparison and your report folder (Final project, below) in another, each from its own branch. Include:

- Your name or your group members' names, and the affected task names.
- A brief description of what you changed and why.
- The settings needed to reproduce your runs: your `./run.sh sweep` commands and any change to `benchmark/config.yaml`.
- Your `harnesses/<name>/` folder, or your harness's pin and runner, if you changed or added a harness. For a fork of an existing harness, the pin names your public fork of its repository and the exact commit.
- A short comparison with your baseline on the same model and cases (report section 5).
- A download link to your outputs, if you share them. Don't commit run folders: `outputs/` is git-ignored.

---

## Final project (please read very carefully)

Please submit your final report through Canvas as a PDF, following the format below. Only the report PDF should be submitted through Canvas.

A LaTeX template for it is in `appendix/announcement/report-template/`. Copy that folder to `reports/<NetID>/`, with the NetID of one team member, and list your tasks, models and harnesses in its `report.yaml`. Then, from the top of the repo, run `uv run --with matplotlib reports/<NetID>/make_numbers.py`. It reads your runs in `outputs/` and writes the main figure, the Task 0 tables and `numbers.tex`, a macro for every number, so that every number in the report comes from the runs. matplotlib is used for this command only and is not added to the benchmark's environment. To make the PDF, install TeX (on macOS, MacTeX or `brew install --cask mactex-no-gui`; on Ubuntu or WSL2, `sudo apt install texlive-latex-extra latexmk`) and run `latexmk -pdf report.tex` in that folder, or upload the folder to Overleaf. The folder goes in your harness's pull request (Step 5).

You must also check in your code through a pull request, as in Step 5 above. If that process does not work, you may send a separate ZIP file containing your code, Makefile, instructions for running the code, and a script that generates the main plot in your report.

Final Report Due: December 15, 11:59 p.m. CT

IMPORTANT: The report MUST include the NetIDs of ALL team members.

Each team member's own 5 tasks from Step 3 are the tasks your team evaluates, so a team of three works with 15 tasks, and the report covers all of them.

Final Report Format

0. Explore and Evaluate the Benchmark (Task 0)

Before developing your improvements, spend time exploring the benchmark. Run each of your tasks (each member's 5 from Step 3) with the reference harnesses through the benchmark's run commands, using different models through OpenRouter (Step 4 says how to add a model), to understand how they behave and where they succeed or fail.

Include these results in your report, organized by task and model. For each task–model combination, report:

- Model used
- Cached tokens
- Input tokens
- Output tokens
- Success or failure
- For failures: where the execution failed and why
- Latency

Each run's `result.json` records all of these (its input tokens include the cached ones). Present these results in a table so they are easy to compare. Report the results for each task separately rather than providing only an aggregate across all tasks.

1. Task Selection — 1–2 paragraphs

Describe your tasks (each member's 5 from Step 3) and explain why they are representative of the problem you are studying. Be specific about what each task involves and why it is useful for evaluating your hypothesis.

2. Task Validation

Explain how you built the validation subroutine for each task. How does it verify correctness without an LLM call? Why can it be trusted to catch all corner cases within the task's defined scope?

Describe how you developed and checked the validator, and include any prompts you used during that process.

3. Your Idea and Hypothesis — 1–2 paragraphs

Describe your idea and explain why it should improve agentic efficiency. State a concrete hypothesis and explain the mechanism behind the expected improvement. Be as specific as possible.

Example of a bad description:

"We made the harness more efficient by reducing tokens using randomized algorithms."

Examples of good descriptions:

a. Financial transaction tasks: "Our hypothesis is that the LLM wastes tokens by repeatedly processing the full task context, even when a subtask requires only a small part of it. We added a search module that retrieves the information relevant to each subtask before the LLM call. We compare token usage and task success against the same harness using the full context."

If your approach instead uses Bloom filters or minwise hashing to detect redundant information, explain exactly what is stored or compared, where the method runs in the harness, and how it reduces redundant context.

b. Insurance claims tasks: "Our hypothesis is that the agent wastes tokens and time by repeating validations it has already completed, even when the earlier results are available in its context. We added a structured history checker that records completed validations and their inputs, and prevents repeated checks when those inputs have not changed. We compare token usage, latency, and task success against the original harness."

Your description should make clear what you changed, why it should help, and how you will test that claim.

4. Dataset Design and Variation

Explain why your dataset is sufficient to test your hypothesis, despite its small size.

What variations are represented across your tasks? How do they differ in inputs, structure, or complexity? Explain why these differences provide some confidence that your results reflect a meaningful improvement rather than a narrow artifact of the selected tasks.

Describe how you ensured that the evaluation measures the effect of your proposed idea and is not driven by unrelated factors or misleading shortcuts.

5. Baseline and Fair Comparisons

Clearly identify your baseline and provide links to any baseline codebase you used. The benchmark's reference harnesses, run on the same model and cases, can serve as baselines.

You must report numerical baseline results. Compare your method against a baseline that does not include your proposed modification. Reporting only your method's results, without a baseline comparison, is not sufficient.

An apples-to-apples comparison of harnesses must use the same underlying LLM. Compare your modified harness with the baseline using the same model and version, the same task inputs (unmodified, as the bold rule in Step 4 says), and consistent model settings and evaluation conditions.

You may evaluate multiple LLMs, but compare the harnesses separately within each model. This allows you to assess the effect of the harness change without confounding it with a change in the LLM.

6. Harness Modifications

If you use one of the benchmark's reference harnesses as a baseline, or extend it, explain exactly how you used it and what you modified.

Be concrete. For example:

"We added a Bloom filter module and a command-line flag that enables or disables it."

Explain where your changes fit into the existing harness and how they affect its behavior. If you brought in the Rush Lab NanoAgent harness (Step 4), describe its command-line interface and how you wired it into the runner here.

7. Evaluation Metrics

In addition to reporting all the required measurements in Task 0 (section 0), identify the 2–3 primary metrics you are focusing on to evaluate your hypothesis. Explain why these metrics are appropriate.

Describe how you checked that the measurements are stable across multiple trials. What other sources of variation could affect the results, and how did you account for them? Make sure your chosen metrics do not hide effects that would undermine your conclusion.

Be specific and brief.

8. Experimental Results — 1–2 paragraphs per task

Present the metric comparisons between your method and the baseline, holding the underlying LLM fixed for each harness comparison.

For each task, provide 1–2 paragraphs summarizing the experimental results and explaining what they show about your hypothesis.

9. Conclusion — 1 paragraph

Summarize what your experiments demonstrate and why the evidence supports your conclusion.

Running the Benchmark

Install the benchmark.
Follow Step 1 above.

Explore the benchmark and complete Task 0.
Do section 0 above before developing your improvements.

Develop or improve a harness.
You may create your own coding harness using existing open-source implementations, such as Codex, Claude Code, pi, Hermes, dsh, or other harnesses available on GitHub, as references. Follow Step 4 above (`/write-harness <name>`).

Run tasks and evaluate performance.
Execute the tasks using your harness and compare its performance against existing harnesses, using the same underlying LLM for each comparison. Identify opportunities to improve efficiency, functionality, or task performance, then implement and test your improvements.

Submit your contributions.
Develop your changes on branches of your fork of the benchmark repository (Step 1), and test your implementation. Submit your pull requests from that fork against the `student-benchmark` branch, as in Step 5 above, clearly describing your contributions and evaluation results.

Please contact the course staff if you need help.

Best,
Course Staff
