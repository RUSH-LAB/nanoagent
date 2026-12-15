# Reproducing the report's numbers

`make_numbers.py` and `mechanism.py` compute the main experimental measurements and figures from the recorded runs in `outputs/`. `assembly.py` computes the supplemental values documented below. All three run offline. [REPRODUCTION.md](REPRODUCTION.md) gives the commands for the experiment itself.

## Additional assembly values

`assembly.py` writes `assembly_numbers.tex`. It takes the runs `make_numbers.py` counts, measures the initial inspection with `mechanism.py`'s rules and reads the tasks' starting files and the JSON validation's results. None of these values is typed by hand.

| Macros | Source and calculation |
|---|---|
| `Pilot…` | The 50 final Codex and DeepSeek pilots, which are Task 0's Codex runs on DeepSeek (`assembly` in `report.yaml`). Sum `efficiency.tool_calls` over a task's ten cases, divide by ten and classify the unrounded mean by the course's rule. The per-case counts appear in the file's comments and in [the checklist](COMP580-Preassembly-Checks.md). The hash is the task's current code hash, which every counted run has. The right counts in the report use the corresponding per-task Codex macros from `numbers.tex`. |
| `Data…`, `AllCases` | Each case's starting files, as `tasks/<task>/use-cases/` gives them to its runs. Count the files, the cases with one file and with several, and the fewest and most bytes a case starts with. `DataMin` and `DataMax` are the same over all 50 cases. No case's dates move with the run, so the sizes are fixed. |
| `PiInitialOpening` | Mean initial inspection of Pi's 50 Task 0 runs on DeepSeek, its trial 1, by `mechanism.py`'s automatic rules. It equals the mean of `opening` in `mechanism.csv` for Pi in trial 1. |
| `FirstPiSqlShare` | Sum Pi input in SQL 001 and 003 of trial 1, divided by the input of all 50 Pi runs in that trial. |
| `LoopSpend` | Sum the recorded costs of the Task 0 runs that reached the time limit, then round to cents. These are the three Codex runs on Qwen. |
| `PiBeforeRecovery…` | Replace the counted Qwen Pi SQL 003 result with its archived original in the sum across 50 cases, then divide by 50. Only this sensitivity calculation uses the original. |
| `RetainedInputSaved`, `RetainedInputPercent` | The planned sensitivity analysis in `sensitivity.tex`, computed with `make_numbers.py`'s own functions. Exclude SQL 001 and 003 for every configuration. Average each of the remaining 48 cases over its three trials. Subtract the briefing mean from the Pi mean, then divide the unrounded saving by the Pi mean for the percentage. |
| `<Harness><Model>Overlapping` | Of the 900 counted runs, those that ran while another counted run did: a run lasts from `run.started_at` for `efficiency.seconds.total`. One macro for each harness and model, zero where every run ran alone. |
| `SearchedCases`, `TimedOutRuns` | The cases `comparison.searched` names in `report.yaml`; the Task 0 runs whose error says they timed out, the same runs as `LoopSpend`. |
| `<Model>WrongFields` | The model's Task 0 runs the JSON Schema Migration verifier rejected for a record without the wanted keys (`expected the keys` in `check.reason`). |
| `TrialOneLeadHours` | The hours from the end of Pi's first trial, its Task 0 runs on DeepSeek, to the start of the first run of `pi-prompt` or `pi-briefing`, rounded. The clock's offset cancels out. |
| `SmokeCases`, `SmokeRuns` | The smoke cases `assembly.smoke` names, and their runs: each modified configuration's first run of each. The script fails unless those runs started before every other run of their configuration and all were right. |
| `SmokeInstructionMin`, `…Max`, `SmokeToolMin`, `…Max` | For each smoke case, the input tokens the provider reported for the first model call (`raw/model/001.response`). The instruction's tokens are `pi-prompt`'s smoke run minus Pi's first trial; the tool's are `pi-briefing`'s smoke run minus `pi-prompt`'s. The fewest and most over the two cases. |
| `Smoke<Task><Case>Largest` | The bytes of the smoke case's largest starting file. |
| `<Task><Case>PiBriefingShownFirstCall`, `…TrialOneCalls`, `…TwoCalls`, `…ThreeCalls` | For each case `assembly.described` names, its three `pi-briefing` runs: in how many every starting text file and database schema had been shown after the first model call (`shown_after` of `mechanism.py`), and each trial's `efficiency.model_calls`. |
| `JsonChecks`, `JsonPassedOriginal`, `JsonJudged` | Counted from `original-validation/results.txt` and `adapted-validation/results.txt` of the December 14 post-experiment offline validation for task version `e5c62a23`: one line for each check, and the answers judged. These are validation results, separate from model runs. The script fails unless the adapted suite passed every check. |

The prose writes a count up to ten as a word. `assembly_numbers.tex` also defines `\NumberWord` for that: `\NumberWord{\TotalErrors}` prints "five", and LaTeX stops with an error on a count above ten. A count that is the difference or sum of two macros is computed in the text with `\numexpr`, as `\the\numexpr\TotalFailures-\TotalErrors\relax` already was.

Only the JSON validation values can't be recovered from the repository and the run records alone. Their evidence is private and outside the repository, so `report.yaml` doesn't name it, and `assembly.py` stops unless it is given as `assembly.validation=<folder>`. The presentation ZIP already contains all LaTeX inputs. The following commands are only for recreating the generated files from the existing run records.

## Commands

From the top of the repository:

```bash
bash install.sh     # once, with a network: the benchmark's environment, from its lockfiles
uv run --offline --with matplotlib reports/jv88/make_numbers.py
uv run --offline --with matplotlib reports/jv88/mechanism.py
uv run --offline --with matplotlib reports/jv88/assembly.py assembly.validation=<folder of the JSON validation of 2026-12-14>
```

`install.sh` is needed even though nothing is run, because the benchmark reads each harness's version from the installed package. If uv's cache doesn't hold matplotlib yet, leave out `--offline` the first time.

The same records give the same files, byte for byte (checked with uv 0.13.10, Python 3.13.17 and matplotlib 3.11.2, also in a second checkout under another name and path). A run that is missing, or one too many, stops the scripts, and they write nothing.

## What is needed

**The code.** A checkout that holds both the tasks and the two variants. That is the local branch `comp580-restart-runs` at `fef454f63`, which merges `comp580-restart-tasks` (`a1197ac9a`) and `comp580-restart-harness` (`4b799ac32`). Either branch alone fails: the first lacks the variants, the second the final version of the tasks.

| | Version |
|---|---|
| Benchmark | 0.6.2 |
| Task code hashes | `sql-query-repair` 40f48816, `invoice-reconciliation` 7ad84bb8, `json-schema-migration` e5c62a23, `dependency-ordering` 98c847f4, `log-failure-detection` 15d2a4c7 |
| Reference harnesses | claude 2.1.332, codex 0.167.0, hermes 0.19.0, pi 1.8.0, dsh 0.2.2-rc.1 |
| Variants | `pi-prompt` 1.8.0+442e4a92, `pi-briefing` 1.8.0+015b623f |
| Models | `deepseek/deepseek-v4.1-flash-1017`, `qwen/qwen3-coder-next` |

**The run records.** They stay on the computer that made the runs: git ignores `outputs/`, and the raw transcripts aren't published. The scripts count 900 runs, 500 of Task 0 and 450 of the comparison with 50 in both:

| In `outputs/<run>/` | Read by |
|---|---|
| `result.json`, `transcript.json`, `raw/model/calls.jsonl` | both |
| `raw/model/<call>.response`, `workspace/` | `mechanism.py` |

`make_numbers.py` also reads `outputs/superseded/`. A suspension of the computer interrupted three Task 0 runs, and each was made again once. Two of the interrupted runs left a result and are kept there. The third, named in `report.yaml`, left none: it is still in `outputs/`, unscored.

The report's Section 0 gives the sweep commands. One of them is reconstructed, because the command as typed wasn't recorded: the Invoice and JSON pilot, `./run.sh sweep 'tasks=[invoice-reconciliation,json-schema-migration]' 'harnesses=[codex]' max_parallel=2`.

The full LaTeX package list is in `report.tex`. See [README.md](README.md) for the build command.

## Files

| File | What it is |
|---|---|
| `report.yaml` | The settings of the three scripts: tasks, models, harnesses, the comparison and its statistics, and the supplemental numbers' pilots, smoke and described cases, and evidence |
| `make_numbers.py` | Task 0 and the comparison, from `result.json`: `numbers.tex`, `failure_numbers.tex`, `task0.tex`, `task0_notes.tex`, `comparison.tex`, `secondary.tex`, `stability.tex`, `sensitivity.tex`, `main_plot.pdf`, `paired_plot.pdf` |
| `failure_analysis.csv` | An input, not an output: the exploratory analysis of why Task 0 runs failed, one row for each of the 500 runs |
| `mechanism.py` | How the comparison's runs inspected their workspace, from the transcripts: `mechanism_numbers.tex`, `mechanism.tex`, `mechanism_exploratory.tex`, `mechanism.csv` |
| `assembly.py` | The supplemental numbers, from the same runs, the tasks' starting files and the JSON validation evidence: `assembly_numbers.tex` |

`numbers.tex`, `failure_numbers.tex`, `mechanism_numbers.tex` and `assembly_numbers.tex` define the macros, and no name is in two of them; the report inputs all four. `mechanism.csv` has a row for each of the 450 comparison runs, so the mechanism's numbers can be recomputed without the transcripts.

## Where the macros come from

No measured number is typed by hand, except those listed under "Numbers still typed" below. A macro's name is put together from what it counts; digits are spelled out (`Three`, `ZeroZeroOne`). Medians of input tokens have one decimal, all others are printed as before.

| In `numbers.tex` | Number | Source |
|---|---|---|
| `\<Harness><Model>…`, `\<Model>…`, `\<Task><Harness><Model>…` | Task 0: runs, runs right, accuracy, mean cached, input and output tokens, median input tokens (`InputMedian`), mean latency and model calls, total cost | `result.json` of the 500 Task 0 runs |
| the same, `\<Task><Model>…` and `\Total…`, ending in `Failures`, `NoAnswerBlock`, `NoOutputFile`, `AnswerRejected`, `Errors` | The official failures, and what the verifier or the harness reported for each | `error` and `check.reason` in the same files |
| `\Interrupted…`, `\Replacement…` | The three runs a suspension interrupted, where they left a result, and the runs that replaced them and count | `outputs/superseded/`, and the run `report.yaml` names |
| `\Hermes<Model>UnknownToolRuns`, `…Right` | Hermes runs in which the model asked for a tool Hermes doesn't have, and how many of them were right. Before commit `b7682a6e0` such a run lost its record | The tools offered and the calls made, in `transcript.json` |
| `\Comparison…`, `\<One>Vs<Other>…`, `\Late…`, `\Typical…` | The comparison, its paired differences and intervals; `Late` is trials 2 and 3 only | `result.json` of the 450 comparison runs |
| `\Trial<Number><Configuration>…`, `\Spread<Configuration>…` | Each trial on its own, and the standard deviations between cases and between the trials of a case; as in `stability.tex` | the same |
| `\SeveralFiles…`, `\OneFile…` | Prediction 4, with the number of cases in each group; as in `sensitivity.tex` | the same |
| `\PostHocWithoutSearched…`, `\PostHocWithoutLongRuns…` | Prediction 4 without SQL 001 and 003, and without the four long runs | the same |
| `\PostHoc<One>Vs<Other>InputFromSearched`, `…InputFromOthers`, each also with `Share` | The part of SQL 001 and 003, and of the other cases, in the mean difference in input tokens | the same |
| `\PostHocLongRun<Configuration><Task><Case>…` | Trial, input tokens and model calls of each long run | the same |

`mechanism_numbers.tex` comes from the transcripts of the 450 runs and names the status of each macro beside it.

**Why runs failed is kept apart.** The official outcome of a run is its `result.json`, and only that is counted in `numbers.tex` and the tables. `failure_numbers.tex`, whose macros all start with `\Exploratory`, holds an exploratory analysis made after the results were known. It gives every failed run one category by fixed rules and changes no outcome. `make_numbers.py` stops if `failure_analysis.csv` and the official outcomes differ in any run.

The two don't count the same thing, so their numbers don't add up to each other. `NoAnswerBlock` is what the verifier said. The analysis asks whether the skill was opened before it looks at the answer's form, so most replies without an answer block are in `SkillNotAccessed`.

| Column of `failure_analysis.csv` | Meaning |
|---|---|
| `outcome` | The official outcome, for the comparison above |
| `category` | The first cause that holds, from the outside in: provider error, loop until the time limit, invalid tool requests, skill not accessed, missing output file, answer block missing or malformed, incorrect answer |
| `skill_opened` | 1 if the skill's whole text was returned to the model |
| `solution` | The solution the reply states, put into the required form and given to the case's verifier: right, partly, wrong or not stated. A few of these readings may be wrong, as fixed rules find the solution in free text |

The file is an extract of the analysis's own record of each run (`all-runs.csv`, SHA-256 `663f6b6b36bcef05be03103e425c2653c180102957f66913973b581afafd441a`), which is kept with the private evidence.

## What was planned, and what wasn't

The hypothesis was written before Pi's first trial. The methodology was frozen after that trial and before the first run of a variant. The experiment wasn't preregistered.

| Status | Analyses |
|---|---|
| Predefined | The primary and secondary measurements, the 95% intervals, the four predictions, the planned sensitivity analyses, and the check that subsequent model calls don't rise |
| Exploratory, in the same methodology | The length of the initial inspection, its tokens, every text and schema shown after the first call (database rows excluded), and whether shorter inspections go with savings |
| Exploratory, files on screen | When the starting files had been displayed. Its rules were frozen after the four smoke runs and before the other 396 runs |
| Post hoc, after the results were known | In `sensitivity.tex`, each named so, and in the macros that start with `PostHoc` or contain `Typical` |
| Exploratory, after the Task 0 results were known | Why runs failed: `failure_numbers.tex` |

`mechanism.py` is separate from the benchmark's scoring. It uses all 450 runs, also the four of `pi-briefing` that never called the tool, changes no result and decides no prediction. Its header defines each measure.

## Numbers still typed

These numbers are written in the text, not generated:

- **The design and its settings**, which the runs don't measure: five tasks with ten cases each, three trials, the 900-second limit, the output limit of 943,718 tokens, medium reasoning effort, the seed 580 and the tolerance of three runs (both also in `report.yaml`), the briefing's limit of 8,192 bytes, the course's difficulty thresholds, versions, case numbers, and the settings in the commands (`max_parallel`, `repeats`).
- **What the cases hold**: deliveries of 15 and 30 minutes, $35.00 and SO-5526 in Section 0.
- **Statements about one run**: the refused request of Pi on Qwen in Dependency Ordering 009, which counted as one call.
- **"All ten cases"** in Section 8.1 (Invoice Reconciliation): it is the task's number of cases. The claim that model calls and input tokens both fell in every case holds by `\InvoiceReconciliationPiBriefingVsPiCallsFewer` and `\InvoiceReconciliationPiBriefingVsPiInputFewer`, both 10.
- **Private evidence the scripts don't read**:
  - Table 5 in Section 2.2 (36 one-cent changes, the 362,880 orders and the 288 accepted, September 30), from the Section 2 verifier tests.
  - The 47 offline checks of the briefing: the last line of `validation/results/checks.txt` in the harness's development evidence reads "47 checks passed, 0 failed".
  - The 105 scripted runs: the README of that evidence counts them, and `validation/results/runs.txt` there gives their results.
- **The clock**: the computer's clock was about two hours fast. The run records hold only its times, so the offset comes from comparing it with the real time, not from the records.
