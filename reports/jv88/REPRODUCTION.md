# Reproducing the Pi comparison

James Vescovo · jv88 · COMP 580

**For the existing report, compile `report.tex` from this folder.** The benchmark commands below make live model requests and may incur charges. They document the comparison for readers who want to repeat it. No new requests are needed for the PDF. To regenerate the original statistics from saved local outputs, see [NUMBERS.md](NUMBERS.md).

## Question and comparison

Does combining initial workspace inspection reduce model calls and input tokens while maintaining accuracy? I also tested whether offering the briefing tool adds anything to a shared instruction.

| Configuration | Version | Change relative to Pi |
|---|---|---|
| `pi` | `1.8.0` | Reference implementation |
| `pi-prompt` | `1.8.0+442e4a92` | One system instruction |
| `pi-briefing` | `1.8.0+015b623f` | Same instruction plus the optional MCP tool |

The two variants use the same sentence in their respective `harness.yaml` files.

> Where possible, combine independent preliminary inspections of the workspace, such as listing its files and reading the small ones, in your first response instead of spreading them over several responses.

The additional server in `harnesses/pi-briefing/briefing_server.py` provides `mcp__workspace__briefing`. The reply has an 8,192-byte limit, including headings. It lists paths, includes small text files and SQLite schemas, and omits database rows. The agent still opens the skill separately. Section 6 gives the full policy. There is no tool-only condition.

## Code and settings

The experiment used the course [Pi runner](https://github.com/RUSH-LAB/nanoagent/tree/ddce1dbcbdfa271242b5c5665d86098f406f3bd0/benchmark/pi-runner) and [configuration](https://github.com/RUSH-LAB/nanoagent/blob/ddce1dbcbdfa271242b5c5665d86098f406f3bd0/benchmark/config.yaml) at upstream commit `ddce1dbcbdfa271242b5c5665d86098f406f3bd0`.

| Component | Recorded value |
|---|---|
| Benchmark | 0.6.2 |
| Reference model for all three configurations | `deepseek/deepseek-v4.1-flash-1017` |
| Provider | Nebius through OpenRouter, fallback disabled |
| Reasoning effort | Medium |
| Maximum output tokens | 943,718 |
| Run timeout | 900 seconds |
| Execution | Serial, with the same sandbox, tasks, inputs, skills and verifiers |
| Sample | 50 cases, three trials for each configuration |
| Analysis | Equal weight per case, paired bootstrap with 10,000 resamples and seed 580 |
| Experiment task branch | `comp580-restart-tasks` at `a1197ac9a` |
| Experiment harness branch | `comp580-restart-harness` at `4b799ac32` |
| Local integrated checkout | `comp580-restart-runs` at `fef454f63` |

Use a separate checkout containing both contributions. Once the pull request heads are available, fetch both from the student fork, check out the harness commit on a new local branch, and merge the task commit into that local branch. Install the dependencies with `bash install.sh` as the course README directs. Confirm the hashes below and the harness versions before running. The integration commit was local. Its availability on GitHub is not assumed.

### Frozen tasks and pilot results

| Task | Final hash | Correct | Total tool calls | Mean per case | Difficulty |
|---|---|---:|---:|---:|---|
| SQL Query Repair | `40f48816` | 10/10 | 69 | 6.90 | Hard |
| Invoice Reconciliation | `7ad84bb8` | 10/10 | 43 | 4.30 | Hard |
| JSON Schema Migration | `e5c62a23` | 10/10 | 55 | 5.50 | Hard |
| Dependency Ordering | `98c847f4` | 10/10 | 39 | 3.90 | Medium |
| Log Failure Detection | `15d2a4c7` | 10/10 | 41 | 4.10 | Hard |

The pilots used Codex 0.167.0 on the default DeepSeek model. Tool calls include failed tool executions as recorded. The same 50 results count toward Task 0.

### Configuration changes outside the Pi comparison

The benchmark’s DeepSeek settings stayed unchanged. Task 0 also used `qwen/qwen3-coder-next`, added to `Model` in `benchmark/run.py`. The following entry was added under `models` in `benchmark/config.yaml` for the recorded evaluation.

```yaml
  qwen/qwen3-coder-next:
    provider: parasail
    max_output_tokens: 235929
    context_window: 262144
    input_modalities: [text]
    prices > run.Prices: {input: 0.12, cached_input: 0.07, cache_write: 0.12, output: 0.80}
```

With permission, I changed the Hermes recording logic in `benchmark/harnesses.py` to count a request for an unavailable tool as one failed tool call. This preserved the result when Hermes had already responded to the request. It left scoring unchanged. Section 0.8 documents its effect. Neither Qwen nor Hermes was used to compare the three Pi configurations.

## Running the comparison

Use a fresh output location in a separate checkout for a new replication. Running in the original checkout with its complete records skips completed cases. The benchmark treats `repeats` as the target total per case and configuration. Use the commands in order, from the benchmark root.

### Pi baseline

The first Pi trial already existed from Task 0. This is the equivalent baseline command for an empty run directory. The steps below reuse completed results.

```bash
./run.sh sweep 'tasks=[sql-query-repair,invoice-reconciliation,json-schema-migration,dependency-ordering,log-failure-detection]' 'harnesses=[pi]' 'models=[deepseek/deepseek-v4.1-flash-1017]' 'max_parallel=1' 'repeats=1'
```

### Four smoke runs included in trial 1

These are the expanded commands in the recorded order. Each variant ran SQL 009 and Log 010 once.

```bash
./run.sh run task=sql-query-repair "case='009'" harness=pi-prompt model=deepseek/deepseek-v4.1-flash-1017 repeats=1
./run.sh run task=sql-query-repair "case='009'" harness=pi-briefing model=deepseek/deepseek-v4.1-flash-1017 repeats=1
./run.sh run task=log-failure-detection "case='010'" harness=pi-prompt model=deepseek/deepseek-v4.1-flash-1017 repeats=1
./run.sh run task=log-failure-detection "case='010'" harness=pi-briefing model=deepseek/deepseek-v4.1-flash-1017 repeats=1
```

### Recorded comparison passes

The benchmark fills only missing repeats. The three commands added 96, 150 and 150 runs in that order. The harness order changes between passes.

```bash
./run.sh sweep 'tasks=[sql-query-repair,invoice-reconciliation,json-schema-migration,dependency-ordering,log-failure-detection]' 'harnesses=[pi-prompt,pi-briefing]' 'models=[deepseek/deepseek-v4.1-flash-1017]' 'max_parallel=1' 'repeats=1'
./run.sh sweep 'tasks=[sql-query-repair,invoice-reconciliation,json-schema-migration,dependency-ordering,log-failure-detection]' 'harnesses=[pi-briefing,pi,pi-prompt]' 'models=[deepseek/deepseek-v4.1-flash-1017]' 'max_parallel=1' 'repeats=2'
./run.sh sweep 'tasks=[sql-query-repair,invoice-reconciliation,json-schema-migration,dependency-ordering,log-failure-detection]' 'harnesses=[pi,pi-prompt,pi-briefing]' 'models=[deepseek/deepseek-v4.1-flash-1017]' 'max_parallel=1' 'repeats=3'
```

### Accounting and interpretation

| Stage | Pi | Prompt | Briefing | Total |
|---|---:|---:|---:|---:|
| Trial 1 from Task 0 | 50 | 0 | 0 | 50 |
| Trial 1 smoke runs | 0 | 2 | 2 | 4 |
| Remainder of trial 1 | 0 | 48 | 48 | 96 |
| Trial 2 | 50 | 50 | 50 | 150 |
| Trial 3 | 50 | 50 | 50 | 150 |
| **Total** | **150** | **150** | **150** | **450** |

The reused Pi runs happened about nine hours before the first variant runs. All three trials form the primary analysis. Trials 2 and 3 alone provide a planned sensitivity check. Task 0 and the comparison share 50 results, giving 500 + 450 − 50 = 900 unique runs.

All three configurations passed 150 of 150 runs. Mean calls per run were 4.81 for Pi, 4.27 for the instruction and 3.43 for the briefing. Offering the tool under the shared instruction saved 0.83 calls on average. This difference uses unrounded case means. The additional effect on mean input tokens and cost was inconclusive. The average token reduction compared with unmodified Pi was sensitive to two long SQL cases. See Sections 7–9 for decision rules, paired intervals and limitations.

## Task 0 commands

Section 0.1 contains the Codex pilots and the sweep pattern for the five reference harnesses. This [Markdown copy of Section 0](COMP580-Section-0-Revised.md) preserves the shell quoting. The original Invoice and JSON pilot command was not recovered. Section 0.1 gives an equivalent command that reproduces the configuration the recorded execution times show, two cases in parallel. The reference sweeps and the three suspension replacements were separate from the Pi comparison.
