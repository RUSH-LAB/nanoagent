<!--
Report assembly for James Vescovo, NetID jv88. Only Sections 1–7 below are report text.
Use the course template in reports/jv88/. Put the NetID in the author line. Keep the section headings, the quoted instruction and both baseline links. Use automatic figure and table numbering, and keep each harness version on one line.
Use the verified macros in the LaTeX report. Section 1 uses the Codex tool calls in assembly_numbers.tex. Keep the 150-run Pi comparison baseline separate from the 50 Pi runs in Task 0. Flag any mismatch before changing a value.
For Section 2.4, include figures/verifier-workflow.pdf once at the text width. Use the supplied PDF for LaTeX and the PNG for Markdown. The editable figure source is in figures/verifier-workflow.tex. The GitHub link is the permalink to reports/jv88/verifier-prompts/README.md at commit b00a57613780f10dd6a366fa5326fc8c5156190d, which added the prompt records and the diagram to the harness branch. It works once that branch is pushed.
-->

## 1. Task Selection

The five tasks I analyzed represent common data processing and software development problems. In SQL Query Repair, the agent corrects a faulty query so it returns the requested results. Invoice Reconciliation compares invoices with payment records to find the remaining balance on each invoice. JSON Schema Migration requires the agent to transform old records to match a specified JSON schema. Dependency Ordering determines a valid execution order for workflow jobs or identifies a circular dependency. Log Failure Detection uses execution logs to determine each job’s status and identify which jobs need attention.

I selected these tasks because they all require the agent to locate and inspect workspace files, but the work that follows varies. In Invoice Reconciliation and JSON Schema Migration, the agent can begin processing data after reading small text files. Other tasks may require additional inspection, such as examining database rows, applying a patch to a workflow, or searching through a large log. This variation allows me to evaluate whether combining workspace inspections can reduce model calls and input-token consumption while maintaining task correctness across different computational problems.

**Task difficulty in the Codex pilots**

| Task | Final hash | Correct | Tool calls | Mean tool calls per case | Difficulty |
|---|---|---:|---:|---:|---|
| SQL Query Repair | `40f48816` | 10/10 | 69 | 6.90 | Hard |
| Invoice Reconciliation | `7ad84bb8` | 10/10 | 43 | 4.30 | Hard |
| JSON Schema Migration | `e5c62a23` | 10/10 | 55 | 5.50 | Hard |
| Dependency Ordering | `98c847f4` | 10/10 | 39 | 3.90 | Medium |
| Log Failure Detection | `15d2a4c7` | 10/10 | 41 | 4.10 | Hard |

*I used Codex 0.167.0 with DeepSeek V4.1 Flash and counted tool calls across the ten cases for each task. A mean above two and at most four is medium. A mean above four is hard. All five tasks met the course requirement.*

## 2. Task Validation

I kept the original prompts and starting files for cases 001–005 and added five cases (006–010) to each task. With Claude Code’s help, I revised and tested the shared Python solver for each task. For SQL Query Repair, I also changed the individual verifier scripts for cases 001–005. The other four tasks kept their original case scripts for 001–005.

Each case script identifies the starting files and any conditions from the request, such as a target job or a cutoff time. The solver uses the original files to determine which answers are valid, so edits to the agent’s working copies cannot change the expected result. The verifier checks the final reply or output file without calling an LLM.

### 2.1 How each verifier works

**SQL Query Repair.** The original verifier tested queries on generated databases and rejected valid queries beginning with `WITH`. I added the supplied databases to the tests and allowed `WITH` clauses. The verifier runs one read-only query on a fresh copy of each database and compares the results with rows calculated independently in Python. It checks column names and order. Rows can appear in any order, but each must appear the correct number of times.

**Invoice Reconciliation.** I extended the original balance calculation to handle overlapping payment exports and corrections. The verifier subtracts signed payments from each invoice in whole cents. It counts payments without references separately and counts each reference once across overlapping exports. A correction replaces the earlier payment with that reference. The answer must list every invoice and balance in the original order, including zero balances and credits.

**JSON Schema Migration.** I extended the original converter for flat records to handle mixed schema versions, linked files, successive edits and nested records. The verifier builds the expected user list and compares it with `users_v2.json`. It checks record order, field names, values and data types. Fields within a record can appear in any order. I added a check for duplicate keys because the original parser silently kept the last value.

**Dependency Ordering.** I kept the graph checker and extended the parser to handle requests for one job’s prerequisites, jobs inside reusable workflows and changes from a patch. The verifier accepts any order that lists each required job exactly once after all its prerequisites. If jobs remain and none can run, the answer must report a cycle.

**Log Failure Detection.** A scheduler restart can reset sequence numbers. I changed the verifier to allow repeated numbers and use them only to break timestamp ties. It finds each job’s latest relevant event, accounting for overlapping logs, clock errors, cutoffs and schedules. It checks job statuses in the requested order, counts starts when asked and verifies that the attention list contains exactly the failed, running and missing jobs.

### 2.2 How I tested the verifiers

I reproduced defects, tested the fixes and checked that the original answers still passed. I compared the solvers with independent calculations and tested valid alternatives, wrong answers, missing data and malformed submissions. I also changed inputs in temporary copies to confirm that the expected answers changed with them.

**Selected offline checks**

| Case | Test | Result |
|---|---|---|
| SQL 009 | Run the original query on dates stored with and without times. | It worked on the older database but missed September 30 visits on the newer one. The verifier caught the error. |
| Invoice 008 | Count a payment twice across exports or merge distinct payments with different references. | The verifier rejected both sets of balances. It also rejected all 36 one-cent changes. |
| JSON 008 | Treat an omitted field as cleared or ignore an explicit `null`. | The verifier caught an incorrect display name in the first test and an incorrect postal code in the second. |
| Dependency 007 | Compare the ordering function with an independent check of all 362,880 possible orders of nine prerequisites. | Both accepted the same 288 orders and rejected the rest. |
| Log 009 | Stop at midnight and report `close-day-ledger` as running. | The verifier rejected that status because the job succeeded after midnight. |

The course checker passed cases 001–005 for all five tasks. It expects exactly five cases, so I tested cases 006–010 separately using isolated copies of the benchmark. A script changed the expected case numbers in memory while preserving the original checking logic.

After completing the experiments, I reran the JSON Schema Migration validation suite because I had shortened the prompts for cases 006–010 after the original validation. Of the 734 automated checks, 729 passed. The five remaining checks compared the updated prompts against their earlier wording. I replaced the reference wording with the final prompts recovered from the saved Codex pilot records and reran the same validation script. All 734 checks passed, covering 4,136 evaluated answers. The verifier, starting files, skill and expected answers remained unchanged throughout this process.

### 2.3 Limits

Testing a finite set of databases cannot prove that two SQL queries agree on every possible input. The log verifier supports only schedules with one numeric hour and minute per entry.

The SQL and Invoice verifiers can mistake an earlier `<answer>` tag for the start of the final answer. On SQL 007, Qwen running under Codex opened the tag twice. The verifier included part of the explanation in the query and rejected it. The query alone passed a separate check. I found no eligible Invoice run affected by this issue. I kept all official verdicts.

### 2.4 Verifier workflow and development prompts

![Development prompts guide revisions and offline tests. At scoring time, the Python verifier derives the expected result from the original case files and checks the agent’s reply or output file against it.](figures/verifier-workflow.png)

*I used Claude Code to help develop and test the verifiers. Each verifier scores the agent’s work without calling an LLM.*

The GitHub index groups my recovered prompts by task and identifies gaps in the record.

**Verifier prompts on GitHub** <https://github.com/JamesVescovo24/nanoagent/blob/b00a57613780f10dd6a366fa5326fc8c5156190d/reports/jv88/verifier-prompts/README.md>

## 3. Your Idea and Hypothesis

Can a harness reduce model calls and input-token consumption by combining initial workspace inspection into a single operation while maintaining task correctness? Does a dedicated inspection tool provide additional benefits over prompt-based instructions alone? I reviewed archived Pi runs and preliminary Codex trials and found that agents frequently spent several model calls locating and reading input files before beginning computation. With each call, Pi resends the conversation history, tool definitions, and system instructions. Claude Code suggested a workspace briefing tool. I compared the same instruction with and without the briefing tool to measure what the tool added, where it saved calls, and whether those savings held across tasks and repeated trials.

I hypothesize that providing an agent with a tool that combines workspace inspection and input retrieval will reduce the average number of model calls and total input-token consumption while maintaining task correctness. I expect the greatest improvements on tasks that require multiple preliminary file inspections before computation can begin. To test this, I compared three configurations of Pi using the same model and use cases. The first uses unmodified Pi, the second adds a system instruction to encourage combined inspection, and the third adds the same instruction and a tool that retrieves file listings, small text files, and database schemas in a single operation. Combining these inspections should reduce how often Pi resends the same information. The extra text describing the tool and any repeated file reads could offset these savings. Prompt caching may also limit how much money is saved by reducing input-token consumption.

## 4. Dataset Design and Variation

The dataset consists of 50 use cases distributed evenly across five tasks. Each task contains five original use cases provided by the benchmark and five additional use cases that I designed to introduce different computational challenges and boundary conditions. The 50 use cases contain 85 starting files. I grouped the cases by whether they contained one file or several to test my prediction that cases requiring multiple preliminary inspections would benefit more.

**Dataset characteristics across the five benchmark tasks**

| Task | Total files | Single-file cases | Multiple-file cases | Input size range (bytes) |
|---|---:|---:|---:|---:|
| SQL Query Repair | 21 | 0 | 10 | 8,556–24,920 |
| Invoice Reconciliation | 23 | 0 | 10 | 583–3,224 |
| JSON Schema Migration | 13 | 8 | 2 | 234–4,690 |
| Dependency Ordering | 13 | 7 | 3 | 847–7,242 |
| Log Failure Detection | 15 | 7 | 3 | 776–17,680 |
| **Total** | **85** | **22** | **28** | **234–24,920** |

*Input size represents the combined size of the starting files for an individual use case.*

The tasks vary in how the agent retrieves and processes information. Invoice Reconciliation requires comparing records across several small files. In SQL Query Repair, the agent can inspect database schemas, execute queries, and examine individual records. JSON Schema Migration introduces variation in data formats and relationships between records. Dependency Ordering requires interpreting relationships within and across workflow files, while Log Failure Detection requires identifying relevant events in potentially large and noisy logs. These differences let me test when a single inspection provides enough information to begin computation and when additional retrieval is necessary.

To ensure a fair comparison, I evaluated all three harness configurations using identical user prompts, starting files, expected answers, and verifiers. I designed the additional use cases around realistic requirements and avoided introducing unnecessary files or repeated inspections that would artificially favor the briefing tool. Several cases contain irrelevant information that the agent must distinguish from the data needed to complete the task. The verifiers independently derive expected results from the starting files and accept alternative valid solutions where appropriate. I also reviewed recorded tool outputs for evidence that agents saw benchmark answers or verifier code. I found no such exposure, although the recorded outputs cannot establish everything the agents could have accessed.

I evaluated each configuration three times per use case to measure variation between executions. Pairing the configurations on the same 50 cases reduces the influence of differences in task difficulty. Because the three trials of a case share the same inputs, I used the 50 distinct cases as the units of statistical resampling.

File count is only an approximation of inspection complexity. An agent can retrieve several files through a single command, while a large individual file may require multiple inspections. SQL Query Repair and Invoice Reconciliation account for 20 of the 28 multiple-file cases, making it difficult to separate the effect of file count from the type of task. The dataset supports a controlled comparison across these five tasks. Larger workspaces and other types of tasks may produce different results.

## 5. Baseline and Fair Comparisons

I used the unmodified Pi harness (version 1.8.0) provided by the course benchmark as my baseline. Pi provides the tools needed to locate, read, and process workspace files, making it suitable for evaluating whether combining initial workspace inspections improves efficiency. The [original Pi runner](https://github.com/RUSH-LAB/nanoagent/tree/ddce1dbcbdfa271242b5c5665d86098f406f3bd0/benchmark/pi-runner) and [benchmark configuration](https://github.com/RUSH-LAB/nanoagent/blob/ddce1dbcbdfa271242b5c5665d86098f406f3bd0/benchmark/config.yaml) are available in the course repository at the commit used for this comparison.

**Baseline and experimental harness configurations**

| Configuration | Version | Modification |
|---|---|---|
| `pi` | `1.8.0` | None |
| `pi-prompt` | `1.8.0+442e4a92` | One additional system instruction |
| `pi-briefing` | `1.8.0+015b623f` | The same instruction and the workspace briefing tool |

Comparing `pi-prompt` with `pi` measures the effect of the instruction alone. Comparing `pi-briefing` with `pi-prompt` measures the additional effect of offering the tool under the same instruction. Comparing `pi-briefing` with `pi` measures the combined effect of both changes.

Across all 150 baseline runs, Pi completed every use case correctly, averaging 4.81 model calls, 30,824 input tokens, $0.00448 in execution costs, and 11.75 seconds per run. Median input-token consumption was 12,922.5 tokens. These measurements serve as the reference for evaluating both modified configurations in Section 8.

I evaluated all three configurations using DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`) through Nebius, with provider fallback disabled. I maintained the same reasoning effort (medium), maximum output-token limit (943,718), execution timeout (900 seconds), benchmark version (0.6.2), and sandbox environment. All configurations used identical task versions, user prompts, starting files, skills, expected answers, and verifiers. Although I evaluated Qwen3-Coder-Next during Task 0, I limited the experimental comparison to DeepSeek to keep the underlying model fixed.

I evaluated each configuration three times across all 50 use cases, producing 450 experimental results. The 50 existing Pi runs from Task 0 served as the first baseline trial, followed by 100 additional runs. Each modified configuration contributed two initial smoke-test runs and 148 additional runs. Every eligible run was counted exactly once within the comparison.

I executed the runs one at a time and varied the order of the configurations across trials to reduce the influence of execution order.

| Trial | First | Second | Third |
|---|---|---|---|
| 1 | `pi` (previously completed) | `pi-prompt` | `pi-briefing` |
| 2 | `pi-briefing` | `pi` | `pi-prompt` |
| 3 | `pi` | `pi-prompt` | `pi-briefing` |

Pi’s first trial took place about nine hours before the first runs of the modified configurations on the same day. Provider response times, caching behavior, and execution order can influence performance. I included all three trials in the primary analysis and used trials 2 and 3 alone for a planned sensitivity analysis. This allowed me to assess whether the observed differences held under more closely matched timing conditions.

## 6. Harness Modifications

I extended the Pi harness by creating two configurations, `pi-prompt` and `pi-briefing`. Both configurations use the original Pi 1.8.0 implementation and retain its existing tools, execution loop, and context management. I implemented the modifications through the benchmark’s built-in support for additional system instructions and tools.

### 6.1 System-Prompt Modification

For `pi-prompt`, I created a configuration file at `harnesses/pi-prompt/harness.yaml` that adds the following sentence to Pi’s system prompt.

> Where possible, combine independent preliminary inspections of the workspace, such as listing its files and reading the small ones, in your first response instead of spreading them over several responses.

This instruction encourages the agent to combine preliminary inspections using its existing tools. The agent retains control over which tools it uses and when it accesses each file. I included the same instruction in `pi-briefing` to isolate the additional effect of providing a dedicated inspection tool.

### 6.2 Workspace Briefing Tool

For `pi-briefing`, I developed a read-only Python tool using the Model Context Protocol (MCP). The configuration file at `harnesses/pi-briefing/harness.yaml` registers an MCP server implemented in `briefing_server.py` in the same directory. When the harness starts, the benchmark makes the tool available to the agent under the name `mcp__workspace__briefing`.

The tool requires no arguments and performs the following operations in a single call.

1. Lists workspace files in alphabetical order by path and gives each file’s size.
2. Returns the complete contents of supported UTF-8 text files that fit within the response limit.
3. Opens SQLite databases in read-only mode and retrieves their schemas without retrieving database rows.
4. Marks files whose contents it omits and gives the reason for each omission.

I limited the complete tool response to 8,192 bytes, including file names and headings, to prevent excessive input-token consumption. When the contents of all files cannot fit, the tool prioritizes smaller files and returns their complete contents. If even the file listing exceeds the limit, the tool returns a partial listing and indicates how many files it left out. It does not follow symbolic links.

I selected the 8,192-byte limit after examining the benchmark workspaces. In larger workspaces, the tool may omit more files, requiring the agent to read them separately. The agent decides whether to invoke the briefing tool and can use its existing tools to retrieve additional information. The briefing excludes the task’s skill instructions, which the agent must access separately. This preserves Pi’s existing skill-loading behavior and keeps the modification focused on workspace inspection.

The tool introduces additional overhead because its definition is included in each model request. In the two preliminary test cases, the system instruction added 41–42 input tokens to the first model request, and the tool definition added another 94–97 tokens. The tool could also expose sensitive information stored in small text files if used outside a controlled benchmark environment.

### 6.3 Implementation and Testing

Before testing the modified configurations with a live model, I performed 47 offline checks covering file discovery, response limits, database access, unsupported files, and read-only behavior. All checks passed. I also completed 105 scripted runs using a simulated model to verify that the configurations worked with the benchmark. Comparisons against Pi’s original requests confirmed that the only changes to the first model request were the additional system instruction and, for `pi-briefing`, the briefing tool.

I then performed four preliminary runs using DeepSeek, testing both modified configurations on SQL Query Repair case 009 and Log Failure Detection case 010. These cases demonstrated two limitations of the briefing tool. In SQL Query Repair, the agent retrieved the database schemas through the briefing but still needed to inspect database rows. In Log Failure Detection, the 17,680-byte log exceeded the response limit, so the agent retrieved it separately using its existing tools.

All four preliminary runs produced correct answers and were included in the first experimental trial. Neither configuration required further modifications.

## 7. Evaluation Metrics

I selected three primary metrics to assess efficiency and task correctness. I adopted the hypothesis before Pi’s Task 0 runs and finalized the evaluation criteria after reviewing that baseline, before testing either modified harness with a live model.

**Primary evaluation metrics and decision criteria**

| Metric | Purpose | Criterion for `pi-briefing` versus `pi` |
|---|---|---|
| Model calls | Requests per run show whether combining inspections saves calls across the entire task. | The 95% confidence interval for the mean paired difference is entirely below zero. |
| Total input tokens | Summing input across requests, including cached tokens, captures both avoided repetition and added tool text. | The same rule applies to the mean paired difference in input tokens. |
| Task correctness | The proportion of runs passing the official verifiers shows whether efficiency gains reduce task success. Errors count as failures. | The observed success rate must equal or exceed Pi’s. |

I counted any decrease in correctness as a loss and separately evaluated a practical tolerance of at most three fewer successful runs out of 150.

### 7.1 Statistical Analysis and Stability

I averaged the three trials for each case and configuration, giving all 50 cases equal weight. For the primary comparison, I calculated `pi-briefing` minus `pi`, so negative differences indicate fewer calls or input tokens. I resampled whole paired cases 10,000 times (seed 580) to calculate unadjusted 95% bootstrap intervals for differences and percentage changes. Intervals containing zero were inconclusive. Those entirely above zero contradicted the predicted reduction.

For the file-count prediction, I measured savings per run as `pi` minus `pi-briefing`. I resampled the 28 multiple-file cases and 22 single-file cases separately. Support required positive savings and a 95% interval entirely above zero for the difference in mean savings (multiple-file minus single-file).

I compared trial averages and measured variation within and between cases. I repeated the analysis using trials 2 and 3 alone and, separately, excluding SQL cases 001 and 003 because of their unusually large baseline inputs. The primary analysis retained all eligible runs, including those where the tool went unused.

### 7.2 Supporting Metrics

I reported median input alongside the mean to show the influence of long runs. I tracked cost, latency, cached and uncached input, output tokens, and tool calls to identify trade-offs.

I also tracked skill access, briefing use, omissions, rereads, and answer-format compliance. I counted consecutive opening calls devoted entirely to inspection. Because the automatic rules could misclassify complex scripts, I added an exploratory measure after the smoke tests to record when file contents and schemas first became visible. I labeled checks developed after reviewing the results as *post hoc*.
