<!--
Section 0 draft for James Vescovo, jv88. Keep this comment out of the report.
Use the template's unnumbered Section 0 heading. Load numbers.tex, failure_numbers.tex and mechanism_numbers.tex. Use TotalRuns, TotalCost, TotalNoAnswerBlock, TotalNoOutputFile, TotalAnswerRejected and TotalErrors for official totals. Keep the exploratory analysis separate. Generate remaining quantitative claims from the final Task 0 records, the inspection data, and the audit evidence. The 2.38 opening calls use the automatic Section 7 rules on the 50 Pi trial 1 records, excluding the three manual reclassifications.
This review draft shows every table and failure ID for readability. In the integrated report, use the report-local generator for task0.tex and task0_notes.tex. Insert each once, keep the generated failure details and call-count notes, and avoid duplicating the draft's table equivalents. The short diagnostic labels in this draft summarize verifier and error messages. Preserve the account redaction. Put each task's observation immediately after its failure list.
The sweep listing uses variable names for the original arguments. Do not run these commands to prepare the report.
-->

## 0. Explore and Evaluate the Benchmark (Task 0)

Before modifying Pi, I evaluated the five reference harnesses on the same 50 use cases. I ran each case with Claude Code, Codex, Hermes, Pi, and DSH using both DeepSeek V4.1 Flash and Qwen3-Coder-Next. I counted one result for each combination of case, harness, and model, including runs that ended in errors. The 500 runs cost $5.47 in total.

| Model | Provider | Correct | Incorrect | Errors | Accuracy |
|---|---|---:|---:|---:|---:|
| DeepSeek V4.1 Flash | Nebius | 249/250 | 1 | 0 | 99.6% |
| Qwen3-Coder-Next | Parasail | 88/250 | 157 | 5 | 35.2% |

DeepSeek completed all but one run correctly. Qwen performed best on JSON Schema Migration (34/50) and had the lowest accuracy on SQL Query Repair (8/50). Each model used a different provider, so the results reflect both the model and the provider.

### 0.1 Benchmark setup and commands

I used benchmark version 0.6.2 and routed requests through OpenRouter with provider fallback disabled. I added Qwen to `benchmark/run.py` and `benchmark/config.yaml`. Each run had a 900-second time limit. The benchmark requested medium reasoning effort, although the Qwen route did not support that setting.

I counted the 50 DeepSeek runs from the Codex difficulty pilots on the final task versions. I also counted completed Qwen pilot runs. The benchmark skipped cases that already had an eligible result.

**Codex pilots on the default DeepSeek model**

```bash
./run.sh sweep 'tasks=[sql-query-repair]' 'harnesses=[codex]' max_parallel=1
./run.sh sweep 'tasks=[dependency-ordering]' 'harnesses=[codex]'
./run.sh sweep 'tasks=[log-failure-detection]' 'harnesses=[codex]' max_parallel=1
```

The Invoice Reconciliation and JSON Schema Migration pilots ran with two cases in parallel. The following command reproduces that configuration based on the recorded execution times.

```bash
./run.sh sweep 'tasks=[invoice-reconciliation,json-schema-migration]' \
  'harnesses=[codex]' max_parallel=2
```

**Reference sweeps**

I ran the remaining sweeps one harness and model at a time. This example shows the command for Pi on DeepSeek. I used the same settings when resuming a sweep.

```bash
tasks=sql-query-repair,invoice-reconciliation,json-schema-migration
tasks=$tasks,dependency-ordering,log-failure-detection
ds=deepseek/deepseek-v4.1-flash-1017
qw=qwen/qwen3-coder-next
h=pi model=$ds
./run.sh sweep "tasks=[$tasks]" "harnesses=[$h]" "models=[$model]" \
  max_parallel=1 repeats=1
```

I set `model` to `$ds` for `pi`, `claude`, `dsh`, and `hermes`, and to `$qw` for `pi`, `claude`, `codex`, `dsh`, and `hermes`. For individual pilot and recovery runs I specified the case, as in this Qwen pilot.

```bash
./run.sh run task=dependency-ordering "case='009'" harness=pi model=$qw
```

Each row in the following tables reports mean token counts and latency across 10 runs, including failures. Total input includes cached tokens. I grouped cases that failed for the same reason within each harness.

### 0.2 SQL Query Repair

**DeepSeek 50/50 correct · Qwen 8/50 correct**

| Model | Harness | Cached | Total input | Output | Correct | Latency (s) |
|---|---|---:|---:|---:|---:|---:|
| DeepSeek | Claude | 69,709 | 85,815 | 3,696 | 10/10 | 30.6 |
| DeepSeek | Codex | 35,738 | 44,026 | 3,301 | 10/10 | 17.8 |
| DeepSeek | Hermes | 72,896 | 85,787 | 2,752 | 10/10 | 28.7 |
| DeepSeek | Pi | 218,598 | 239,571 | 5,058 | 10/10 | 45.4 |
| DeepSeek | DSH | 114,278 | 127,572 | 3,051 | 10/10 | 35.0 |
| Qwen | Claude | 98,093 | 116,957 | 3,101 | 0/10 | 51.6 |
| Qwen | Codex | 1,100,794 | 1,143,581 | 8,468 | 1/10 | 164.0 |
| Qwen | Hermes | 101,491 | 133,107 | 2,162 | 2/10 | 42.2 |
| Qwen | Pi | 41,530 | 57,047 | 3,453 | 1/10 | 53.8 |
| Qwen | DSH | 77,530 | 94,676 | 3,181 | 4/10 | 50.0 |

**Unsuccessful runs (42)**

| Model | Harness | Case IDs | Where and why the run failed |
|---|---|---|---|
| Qwen | Claude | 001, 002, 003, 004, 005, 006, 007, 009, 010 | The final reply lacked the required answer block. |
| Qwen | Claude | 008 | The query assigned excessive fees at the 15- and 30-minute limits. |
| Qwen | Codex | 001, 002, 003, 005, 006, 008, 009 | The final reply lacked the required answer block. |
| Qwen | Codex | 004 | Codex repeated a rejected command until the 900-second limit. |
| Qwen | Codex | 007 | A second opening tag caused the verifier to read explanatory text as SQL. |
| Qwen | Hermes | 001, 002, 004, 006, 007, 008, 009, 010 | The final reply lacked the required answer block. |
| Qwen | Pi | 001, 002, 003, 004, 005, 007, 008, 009, 010 | The final reply lacked the required answer block. |
| Qwen | DSH | 001, 005, 006, 009, 010 | The final reply lacked the required answer block. |
| Qwen | DSH | 008 | The query assigned excessive fees at the 15- and 30-minute limits. |

Qwen omitted the required answer block in 38 of its 42 unsuccessful runs. In case 008, Claude Code and DSH returned the same query. Rounding errors pushed deliveries of exactly 15 and 30 minutes into higher fee categories.

In cases 001 and 003, Pi searched outside the workspace for more information about the task. These two runs accounted for 75% of Pi’s input tokens on DeepSeek across all five tasks. They raised Pi’s mean input to 58,904 tokens per run, well above its median of 13,215.0.

### 0.3 Invoice Reconciliation

**DeepSeek 50/50 correct · Qwen 20/50 correct**

| Model | Harness | Cached | Total input | Output | Correct | Latency (s) |
|---|---|---:|---:|---:|---:|---:|
| DeepSeek | Claude | 44,403 | 59,901 | 2,461 | 10/10 | 18.7 |
| DeepSeek | Codex | 22,144 | 28,041 | 2,106 | 10/10 | 10.3 |
| DeepSeek | Hermes | 40,640 | 52,256 | 1,447 | 10/10 | 13.8 |
| DeepSeek | Pi | 7,347 | 12,379 | 1,502 | 10/10 | 6.2 |
| DeepSeek | DSH | 16,819 | 23,298 | 1,149 | 10/10 | 15.1 |
| Qwen | Claude | 31,046 | 41,158 | 2,504 | 4/10 | 36.5 |
| Qwen | Codex | 51,782 | 66,356 | 3,204 | 6/10 | 52.6 |
| Qwen | Hermes | 32,947 | 52,452 | 1,411 | 1/10 | 24.6 |
| Qwen | Pi | 22,464 | 33,152 | 2,286 | 4/10 | 35.5 |
| Qwen | DSH | 24,480 | 31,519 | 3,196 | 5/10 | 43.9 |

**Unsuccessful runs (30)**

| Model | Harness | Case IDs | Where and why the run failed |
|---|---|---|---|
| Qwen | Claude | 001 | The reply repeated INV-2041 and changed the invoice order. |
| Qwen | Claude | 002 | The final reply lacked the required answer block. |
| Qwen | Claude | 006 | For 004857, the reply gave 1158.33. The expected balance was 1158.30. |
| Qwen | Claude | 008 | For WH10455, the reply gave -960.00. The expected balance was 0.00. |
| Qwen | Claude | 009 | For 26-0428, the reply gave 1000.00. The expected balance was 0.00. |
| Qwen | Claude | 010 | For VH-1190, the reply gave -250.00. The expected balance was 0.00. |
| Qwen | Codex | 001, 004, 006, 009 | The final reply lacked the required answer block. |
| Qwen | Hermes | 001, 002, 004, 005, 006, 007, 008, 009, 010 | The final reply lacked the required answer block. |
| Qwen | Pi | 001 | The invoice order differed from the source file. |
| Qwen | Pi | 004, 007 | The final reply lacked the required answer block. |
| Qwen | Pi | 005 | For SO-5526, the reply gave -35.00. The expected balance was 35.00. |
| Qwen | Pi | 006 | For 004835, the reply gave 227.50. The expected balance was 0.00. |
| Qwen | Pi | 009 | A second, malformed copy of the balances caused a format error. |
| Qwen | DSH | 001, 008 | The final reply lacked the required answer block. |
| Qwen | DSH | 005 | For SO-5526, the reply gave -35.00. The expected balance was 35.00. |
| Qwen | DSH | 007 | For LM-26002, the reply gave -5600.00. The expected balance was 0.00. |
| Qwen | DSH | 009 | For 26-0431, the reply gave -1180.00. The expected balance was 1180.00. |

Qwen omitted the answer block in 18 of its 30 unsuccessful runs. Other mistakes included duplicate invoices, incorrect balances, and invoices listed out of order. In case 005, Pi and DSH both reported a credit of $35.00 for SO-5526 when the customer still owed $35.00.

### 0.4 JSON Schema Migration

**DeepSeek 50/50 correct · Qwen 34/50 correct**

| Model | Harness | Cached | Total input | Output | Correct | Latency (s) |
|---|---|---:|---:|---:|---:|---:|
| DeepSeek | Claude | 72,768 | 89,034 | 3,694 | 10/10 | 27.7 |
| DeepSeek | Codex | 37,094 | 43,726 | 3,209 | 10/10 | 11.5 |
| DeepSeek | Hermes | 52,365 | 65,258 | 1,544 | 10/10 | 14.0 |
| DeepSeek | Pi | 13,530 | 19,428 | 1,846 | 10/10 | 7.6 |
| DeepSeek | DSH | 35,277 | 40,416 | 1,589 | 10/10 | 17.9 |
| Qwen | Claude | 58,694 | 72,945 | 2,145 | 7/10 | 36.3 |
| Qwen | Codex | 1,041,178 | 1,075,475 | 4,978 | 8/10 | 135.3 |
| Qwen | Hermes | 61,747 | 86,207 | 1,418 | 4/10 | 26.0 |
| Qwen | Pi | 29,549 | 43,540 | 2,493 | 7/10 | 39.5 |
| Qwen | DSH | 64,570 | 78,414 | 2,760 | 8/10 | 44.2 |

**Unsuccessful runs (16)**

| Model | Harness | Case IDs | Where and why the run failed |
|---|---|---|---|
| Qwen | Claude | 001 | The required file, `users_v2.json`, was missing. |
| Qwen | Claude | 008 | Record 15 needed US in `country_code`. |
| Qwen | Claude | 009 | Record 8 needed 7087 in `postal_code`. |
| Qwen | Codex | 003 | Record 1 needed PL in `country_code`. |
| Qwen | Codex | 009 | Codex repeated a rejected command until the 900-second limit. |
| Qwen | Hermes | 001, 008 | The required file, `users_v2.json`, was missing. |
| Qwen | Hermes | 006, 007, 009, 010 | The first record had the wrong set of fields. |
| Qwen | Pi | 005 | Record 1 needed the Boolean value `false` in `enabled`. |
| Qwen | Pi | 008 | The first record had the wrong set of fields. |
| Qwen | Pi | 010 | Record 15 needed an empty string in `postal_code`. |
| Qwen | DSH | 005 | Record 1 needed the Boolean value `false` in `enabled`. |
| Qwen | DSH | 007 | Record 13 still had uppercase letters in the email address. |

JSON Schema Migration was the only task that required the agent to save its answer as a file. This removed the need for an answer block. Qwen produced the wrong set of fields in five runs. In three others, the verifier could not find the required file.

The high mean input for Codex on Qwen reflects a loop in case 009. Codex repeatedly rejected the same command, and each new request included the growing conversation history. Similar loops occurred in SQL Query Repair 004 and Dependency Ordering 003. Together, these three runs cost $2.04 of the $3.98 spent on Qwen.

### 0.5 Dependency Ordering

**DeepSeek 50/50 correct · Qwen 16/50 correct**

| Model | Harness | Cached | Total input | Output | Correct | Latency (s) |
|---|---|---:|---:|---:|---:|---:|
| DeepSeek | Claude | 23,603 | 39,106 | 1,294 | 10/10 | 10.6 |
| DeepSeek | Codex | 22,656 | 26,590 | 1,443 | 10/10 | 9.1 |
| DeepSeek | Hermes | 40,563 | 52,153 | 973 | 10/10 | 12.5 |
| DeepSeek | Pi | 3,712 | 8,048 | 941 | 10/10 | 4.8 |
| DeepSeek | DSH | 18,125 | 22,122 | 811 | 10/10 | 11.3 |
| Qwen | Claude | 38,189 | 47,182 | 1,061 | 4/10 | 19.3 |
| Qwen | Codex | 807,725 | 840,643 | 5,874 | 1/10 | 154.4 |
| Qwen | Hermes | 87,494 | 113,872 | 1,971 | 4/10 | 34.2 |
| Qwen | Pi | 33,926 | 46,420 | 3,101 | 5/10 | 45.7 |
| Qwen | DSH | 21,485 | 28,195 | 1,243 | 2/10 | 20.6 |

**Unsuccessful runs (34)**

| Model | Harness | Case IDs | Where and why the run failed |
|---|---|---|---|
| Qwen | Claude | 001, 002, 003 | The final reply lacked the required answer block. |
| Qwen | Claude | 006 | The order placed lockers-build before its prerequisite, accounts-client. |
| Qwen | Claude | 008 | The order omitted the jobs inside each deployment workflow. |
| Qwen | Claude | 010 | The reply gave an order even though the workflow contained a cycle. |
| Qwen | Codex | 001, 002, 004, 006, 008, 009, 010 | The final reply lacked the required answer block. |
| Qwen | Codex | 003 | Codex repeated a rejected command until the 900-second limit. |
| Qwen | Codex | 007 | The list included production-fix itself. Only its prerequisites were requested. |
| Qwen | Hermes | 002, 003, 004 | The final reply lacked the required answer block. |
| Qwen | Hermes | 007 | The list included production-fix itself. Only its prerequisites were requested. |
| Qwen | Hermes | 008 | The order omitted the jobs inside each deployment workflow. |
| Qwen | Hermes | 009 | The order kept browser-tests, which the patch removed. |
| Qwen | Pi | 001, 005, 008 | The final reply lacked the required answer block. |
| Qwen | Pi | 009 | Parasail rate-limited the first model request (HTTP 429). |
| Qwen | Pi | 010 | The reply added an empty order after identifying the cycle. |
| Qwen | DSH | 003, 004, 005, 007, 010 | The final reply lacked the required answer block. |
| Qwen | DSH | 006 | The order placed lockers-build before its prerequisite, accounts-client. |
| Qwen | DSH | 008 | The order omitted the jobs inside each deployment workflow. |
| Qwen | DSH | 009 | The order kept browser-tests, which the patch removed. |

In case 007, Qwen included the target job on both Codex and Hermes even though the request asked only for its prerequisites. In case 009, both Hermes and DSH retained a job that the patch removed. The provider rejected Pi’s first request for that case before Qwen could answer.

I kept the benchmark’s recorded call counts. In the Codex timeouts on SQL 004 and Dependency Ordering 003, the last answered call was absent from the count. On Pi, the refused request in Dependency Ordering 009 counted as one call and used no tokens.

### 0.6 Log Failure Detection

**DeepSeek 49/50 correct · Qwen 10/50 correct**

| Model | Harness | Cached | Total input | Output | Correct | Latency (s) |
|---|---|---:|---:|---:|---:|---:|
| DeepSeek | Claude | 24,653 | 41,231 | 2,281 | 9/10 | 14.3 |
| DeepSeek | Codex | 27,494 | 34,347 | 4,158 | 10/10 | 12.8 |
| DeepSeek | Hermes | 31,334 | 44,010 | 1,555 | 10/10 | 14.1 |
| DeepSeek | Pi | 8,704 | 15,094 | 2,434 | 10/10 | 9.2 |
| DeepSeek | DSH | 18,995 | 24,446 | 1,407 | 10/10 | 13.7 |
| Qwen | Claude | 48,614 | 61,112 | 1,521 | 2/10 | 24.9 |
| Qwen | Codex | 44,755 | 57,843 | 1,853 | 2/10 | 34.3 |
| Qwen | Hermes | 61,402 | 90,470 | 2,402 | 1/10 | 39.0 |
| Qwen | Pi | 53,338 | 70,798 | 2,805 | 1/10 | 41.6 |
| Qwen | DSH | 31,334 | 41,997 | 2,201 | 4/10 | 33.1 |

**Unsuccessful runs (41)**

| Model | Harness | Case IDs | Where and why the run failed |
|---|---|---|---|
| DeepSeek | Claude | 005 | The reply listed refresh-features where train-recommender belonged. |
| Qwen | Claude | 001, 006, 007, 009 | The final reply lacked the required answer block. |
| Qwen | Claude | 002 | The attention list incorrectly included send-digest-emails. |
| Qwen | Claude | 003 | The reply added reindex-audit-log before the attention list. |
| Qwen | Claude | 004 | The reply added an explanation after the required queued status. |
| Qwen | Claude | 010 | The attention list incorrectly included build-homepage-nordic. |
| Qwen | Codex | 001, 002, 006, 007, 008, 010 | The final reply lacked the required answer block. |
| Qwen | Codex | 005 | The reply listed refresh-features where train-recommender belonged. |
| Qwen | Codex | 009 | The reply marked refresh-outage-map as failed. It was queued. |
| Qwen | Hermes | 001, 002, 003, 004, 006, 007, 008 | The final reply lacked the required answer block. |
| Qwen | Hermes | 009 | The reply added a try count for collect-meter-readings. |
| Qwen | Hermes | 010 | The attention list incorrectly included build-homepage-nordic. |
| Qwen | Pi | 001, 003, 004, 005, 006, 007, 009, 010 | The final reply lacked the required answer block. |
| Qwen | Pi | 008 | The reply added a try count for fetch-radar-scenes. |
| Qwen | DSH | 002 | The reply listed sync-inventory where send-digest-emails belonged. |
| Qwen | DSH | 005 | The reply listed refresh-features where train-recommender belonged. |
| Qwen | DSH | 006 | The final reply lacked the required answer block. |
| Qwen | DSH | 007 | DSH stopped because the `todo_write` call contained incomplete JSON. |
| Qwen | DSH | 008 | The attention list incorrectly included mosaic-tiles. |
| Qwen | DSH | 010 | The attention list incorrectly included build-homepage-nordic. |

DeepSeek’s only failure occurred in case 005 on Claude Code. It identified every job’s status correctly but listed the jobs in log order. The verifier required the order in the request. Qwen made the same ordering mistake on Codex and DSH.

### 0.7 What the results showed

Of the 163 unsuccessful runs, 158 failed verification and five ended in errors. In 103 runs, all on Qwen, the final reply lacked the required `<answer>` block. In three JSON Schema Migration runs, the required output file was missing. The other 52 responses failed checks on content, ordering, or formatting. The errors included three Codex timeouts, an incomplete tool call on DSH, and a rate limit error on Pi.

Each task’s skill explains how to submit the answer. Qwen passed 88 of the 163 runs in which it opened the skill. It failed all 87 runs in which it did not. I did not control whether the agent opened the skill, so I cannot determine how much of the difference was due to reading it.

To examine the role of formatting, I used a script to extract proposed solutions from unsuccessful Qwen responses and check them in the required format. In 65 of the 162 unsuccessful runs, the extracted solution passed the original verifier. The script could misinterpret a response, so I treated this analysis as exploratory and kept every official verdict.

**Why I used Pi with DeepSeek**

Pi completed all 50 cases correctly on DeepSeek. Using the rules in Section 7, I found that Pi spent an average of 2.38 of its 5.36 model calls on initial inspection. This gave me a way to test whether combining those steps could reduce model calls while maintaining accuracy. I reused these runs as Pi’s first trial in Section 5. With every case already correct, the comparison could reveal a loss in accuracy but could not show an improvement.

### 0.8 Recording issues and timing

In Dependency Ordering 009, Qwen requested `list_directory`, a tool Hermes did not provide. Hermes returned an error to the model, but the benchmark missed the call and could not save a result. With permission, I updated `benchmark/harnesses.py` to record these requests as failed tool calls. A replay confirmed that the agent saw the same response. Scoring stayed unchanged. Without the fix, Hermes would have lost 16 of its 50 Qwen results, including three successes. None of the DeepSeek runs on Hermes had this problem. The original attempt had no official score. The replacement failed verification.

My computer went to sleep during three runs. I repeated each affected case once, preserved the original records, and counted only the replacements. I used `repeats=2` for the two cases that already had a result and `repeats=1` for the interrupted Codex run, which had none.

| Model | Harness | Use case | Original | Replacement |
|---|---|---|---|---|
| DeepSeek | Claude | Log Failure Detection 007 | Correct | Correct |
| Qwen | Pi | SQL Query Repair 003 | Timeout | Incorrect |
| Qwen | Codex | Log Failure Detection 001 | No result | Incorrect |

Pi had already started repeating calls before the computer went to sleep. Replacing that run reduced Pi’s mean input on Qwen from 291,194 to 50,191 tokens and its mean latency from 60.5 to 43.2 seconds. Accuracy stayed at 18/50. Longer runs were more likely to overlap a suspension.

I ran most cases one at a time. The exceptions were 30 Codex runs on DeepSeek and five Hermes runs on Qwen. These overlaps limit latency comparisons. The system clock was about two hours fast. This shifted the recorded start times without changing elapsed time.
