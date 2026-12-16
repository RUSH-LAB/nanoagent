# Task 0 reference runs

Of 500 runs, 124 passed, 365 failed verification and 11 had execution errors. The recorded runs cost $10.52, including reused pilots.

The [case ledger](reference.csv) gives versions, timing, tokens, cost and the first recorded failure reason for each case. The [task notes](tasks.md) describe the frozen inputs, scoring and prior exposure.

Tables show mean tokens and tool calls per run, wall time in seconds and total cost in US dollars. Input includes cached tokens. A pass requires the entire submission to match. Execution errors count in the denominator.

The matrix reuses 50 DeepSeek Codex pilot results, including the revised open-response pilot. After a DSH trace decoding failure under Node 24.10.0, the sweep resumed under Node 26.12.1. It retained 28 completed new runs. The recorded cost excludes 16 attempts that produced no result before the restart.

Regenerate this report from the repository root with `uv run --with matplotlib reports/cf57/reference.py`.

## All tasks

| Model | Harness | Pass | Incorrect | Error | Input | Cached | Output | Calls to tools | Mean s | Median s | USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | claude | 21/50 | 29 | 0 | 298,871 | 265,449 | 12,135 | 14.9 | 45.1 | 28.5 | 1.349 |
| deepseek-v4.1-flash-1017 | codex | 23/50 | 27 | 0 | 269,611 | 247,555 | 16,673 | 15.5 | 56.0 | 41.3 | 1.405 |
| deepseek-v4.1-flash-1017 | hermes | 22/50 | 28 | 0 | 269,580 | 237,668 | 10,083 | 14.2 | 40.2 | 26.5 | 1.155 |
| deepseek-v4.1-flash-1017 | pi | 24/50 | 26 | 0 | 255,231 | 234,821 | 12,854 | 17.2 | 58.3 | 35.2 | 1.148 |
| deepseek-v4.1-flash-1017 | dsh | 23/50 | 27 | 0 | 273,629 | 253,532 | 9,268 | 15.3 | 45.6 | 24.8 | 0.934 |
| qwen3.5-flash-02-23 | claude | 0/50 | 46 | 4 | 188,252 | 0 | 4,276 | 11.2 | 106.9 | 41.3 | 1.889 |
| qwen3.5-flash-02-23 | codex | 0/50 | 45 | 5 | 133,162 | 0 | 4,275 | 9.2 | 55.8 | 49.3 | 0.530 |
| qwen3.5-flash-02-23 | hermes | 0/50 | 50 | 0 | 239,149 | 0 | 5,332 | 12.6 | 63.4 | 50.8 | 0.844 |
| qwen3.5-flash-02-23 | pi | 7/50 | 42 | 1 | 185,162 | 0 | 4,722 | 13.4 | 61.5 | 42.3 | 0.663 |
| qwen3.5-flash-02-23 | dsh | 4/50 | 45 | 1 | 168,332 | 0 | 4,501 | 10.8 | 57.6 | 41.8 | 0.606 |

## exam-digitization

| Model | Harness | Pass | Incorrect | Error | Input | Cached | Output | Calls to tools | Mean s | Median s | USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | claude | 10/10 | 0 | 0 | 144,031 | 120,717 | 5,681 | 9.5 | 20.1 | 19.3 | 0.185 |
| deepseek-v4.1-flash-1017 | codex | 10/10 | 0 | 0 | 154,830 | 139,418 | 6,785 | 10.8 | 22.0 | 18.0 | 0.136 |
| deepseek-v4.1-flash-1017 | hermes | 10/10 | 0 | 0 | 172,047 | 148,723 | 3,670 | 9.3 | 19.9 | 20.3 | 0.123 |
| deepseek-v4.1-flash-1017 | pi | 10/10 | 0 | 0 | 93,568 | 78,758 | 4,220 | 8.9 | 14.5 | 10.5 | 0.100 |
| deepseek-v4.1-flash-1017 | dsh | 10/10 | 0 | 0 | 149,506 | 136,499 | 4,212 | 10.4 | 18.1 | 16.4 | 0.098 |
| qwen3.5-flash-02-23 | claude | 0/10 | 9 | 1 | 220,136 | 0 | 3,758 | 10.0 | 105.1 | 21.8 | 0.319 |
| qwen3.5-flash-02-23 | codex | 0/10 | 9 | 1 | 132,914 | 0 | 5,074 | 9.3 | 56.8 | 39.5 | 0.114 |
| qwen3.5-flash-02-23 | hermes | 0/10 | 10 | 0 | 343,648 | 0 | 4,987 | 15.0 | 57.9 | 36.2 | 0.236 |
| qwen3.5-flash-02-23 | pi | 2/10 | 8 | 0 | 246,428 | 0 | 5,081 | 14.4 | 50.8 | 37.0 | 0.173 |
| qwen3.5-flash-02-23 | dsh | 1/10 | 9 | 0 | 119,662 | 0 | 3,995 | 12.7 | 40.3 | 39.3 | 0.088 |

## noisy-mcq-grading

| Model | Harness | Pass | Incorrect | Error | Input | Cached | Output | Calls to tools | Mean s | Median s | USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | claude | 7/10 | 3 | 0 | 124,922 | 107,712 | 10,386 | 10.0 | 23.1 | 18.5 | 0.183 |
| deepseek-v4.1-flash-1017 | codex | 9/10 | 1 | 0 | 54,769 | 48,141 | 8,701 | 6.3 | 20.1 | 18.5 | 0.127 |
| deepseek-v4.1-flash-1017 | hermes | 7/10 | 3 | 0 | 72,587 | 60,198 | 4,857 | 7.2 | 17.8 | 15.8 | 0.099 |
| deepseek-v4.1-flash-1017 | pi | 10/10 | 0 | 0 | 66,458 | 58,906 | 7,298 | 8.9 | 20.4 | 11.2 | 0.114 |
| deepseek-v4.1-flash-1017 | dsh | 8/10 | 2 | 0 | 43,954 | 39,808 | 4,081 | 7.8 | 12.2 | 11.1 | 0.064 |
| qwen3.5-flash-02-23 | claude | 0/10 | 10 | 0 | 233,413 | 0 | 7,976 | 16.2 | 89.4 | 77.3 | 0.172 |
| qwen3.5-flash-02-23 | codex | 0/10 | 9 | 1 | 74,310 | 0 | 5,129 | 7.2 | 41.2 | 28.3 | 0.062 |
| qwen3.5-flash-02-23 | hermes | 0/10 | 10 | 0 | 288,713 | 0 | 9,984 | 15.8 | 81.4 | 92.2 | 0.214 |
| qwen3.5-flash-02-23 | pi | 3/10 | 7 | 0 | 126,735 | 0 | 5,767 | 11.8 | 42.6 | 30.5 | 0.097 |
| qwen3.5-flash-02-23 | dsh | 2/10 | 8 | 0 | 125,030 | 0 | 6,327 | 11.3 | 52.8 | 31.9 | 0.098 |

## semantic-open-grading

| Model | Harness | Pass | Incorrect | Error | Input | Cached | Output | Calls to tools | Mean s | Median s | USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | claude | 0/10 | 10 | 0 | 99,740 | 73,242 | 10,601 | 6.8 | 26.8 | 25.0 | 0.211 |
| deepseek-v4.1-flash-1017 | codex | 0/10 | 10 | 0 | 81,481 | 69,786 | 18,340 | 5.9 | 57.5 | 56.4 | 0.259 |
| deepseek-v4.1-flash-1017 | hermes | 0/10 | 10 | 0 | 175,896 | 150,925 | 11,249 | 8.8 | 30.8 | 28.3 | 0.219 |
| deepseek-v4.1-flash-1017 | pi | 0/10 | 10 | 0 | 180,538 | 166,310 | 18,656 | 12.9 | 75.0 | 73.3 | 0.277 |
| deepseek-v4.1-flash-1017 | dsh | 0/10 | 10 | 0 | 148,758 | 136,115 | 13,868 | 9.6 | 35.5 | 27.1 | 0.213 |
| qwen3.5-flash-02-23 | claude | 0/10 | 10 | 0 | 89,078 | 0 | 2,645 | 5.8 | 40.8 | 26.9 | 0.065 |
| qwen3.5-flash-02-23 | codex | 0/10 | 8 | 2 | 74,223 | 0 | 2,894 | 6.5 | 29.5 | 26.5 | 0.063 |
| qwen3.5-flash-02-23 | hermes | 0/10 | 10 | 0 | 123,139 | 0 | 3,628 | 6.8 | 34.7 | 37.5 | 0.089 |
| qwen3.5-flash-02-23 | pi | 0/10 | 10 | 0 | 39,737 | 0 | 2,757 | 7.9 | 24.8 | 25.2 | 0.033 |
| qwen3.5-flash-02-23 | dsh | 0/10 | 10 | 0 | 89,464 | 0 | 3,298 | 7.6 | 31.9 | 29.7 | 0.067 |

## regents-algebra-grading

| Model | Harness | Pass | Incorrect | Error | Input | Cached | Output | Calls to tools | Mean s | Median s | USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | claude | 3/10 | 7 | 0 | 683,777 | 644,800 | 24,963 | 30.4 | 106.3 | 93.1 | 0.455 |
| deepseek-v4.1-flash-1017 | codex | 2/10 | 8 | 0 | 739,298 | 713,254 | 33,893 | 38.2 | 122.9 | 115.3 | 0.528 |
| deepseek-v4.1-flash-1017 | hermes | 2/10 | 8 | 0 | 649,724 | 612,134 | 23,222 | 30.3 | 94.3 | 97.0 | 0.428 |
| deepseek-v4.1-flash-1017 | pi | 3/10 | 7 | 0 | 773,544 | 747,494 | 25,983 | 39.6 | 140.2 | 153.2 | 0.435 |
| deepseek-v4.1-flash-1017 | dsh | 3/10 | 7 | 0 | 682,307 | 659,853 | 18,547 | 32.8 | 119.6 | 98.0 | 0.330 |
| qwen3.5-flash-02-23 | claude | 0/10 | 9 | 1 | 99,080 | 0 | 2,784 | 8.0 | 67.6 | 48.1 | 0.072 |
| qwen3.5-flash-02-23 | codex | 0/10 | 10 | 0 | 84,260 | 0 | 3,578 | 8.5 | 53.7 | 58.6 | 0.078 |
| qwen3.5-flash-02-23 | hermes | 0/10 | 10 | 0 | 95,051 | 0 | 2,843 | 8.1 | 38.6 | 43.8 | 0.069 |
| qwen3.5-flash-02-23 | pi | 2/10 | 8 | 0 | 88,589 | 0 | 4,998 | 13.3 | 75.6 | 70.6 | 0.071 |
| qwen3.5-flash-02-23 | dsh | 1/10 | 9 | 0 | 72,267 | 0 | 3,532 | 7.6 | 56.2 | 58.5 | 0.056 |

## regents-ela-grading

| Model | Harness | Pass | Incorrect | Error | Input | Cached | Output | Calls to tools | Mean s | Median s | USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | claude | 1/10 | 9 | 0 | 441,888 | 380,774 | 9,044 | 17.9 | 49.4 | 42.3 | 0.315 |
| deepseek-v4.1-flash-1017 | codex | 2/10 | 8 | 0 | 317,677 | 267,174 | 15,644 | 16.2 | 57.4 | 60.3 | 0.355 |
| deepseek-v4.1-flash-1017 | hermes | 3/10 | 7 | 0 | 277,644 | 216,358 | 7,420 | 15.5 | 38.0 | 33.2 | 0.286 |
| deepseek-v4.1-flash-1017 | pi | 1/10 | 9 | 0 | 162,045 | 122,637 | 8,113 | 15.9 | 41.4 | 26.0 | 0.223 |
| deepseek-v4.1-flash-1017 | dsh | 2/10 | 8 | 0 | 343,619 | 295,386 | 5,633 | 16.0 | 42.4 | 36.0 | 0.230 |
| qwen3.5-flash-02-23 | claude | 0/10 | 8 | 2 | 299,556 | 0 | 4,216 | 15.8 | 231.5 | 129.8 | 1.262 |
| qwen3.5-flash-02-23 | codex | 0/10 | 9 | 1 | 300,105 | 0 | 4,698 | 14.6 | 97.9 | 86.3 | 0.214 |
| qwen3.5-flash-02-23 | hermes | 0/10 | 10 | 0 | 345,194 | 0 | 5,219 | 17.2 | 104.4 | 76.3 | 0.235 |
| qwen3.5-flash-02-23 | pi | 0/10 | 9 | 1 | 424,323 | 0 | 5,004 | 19.7 | 113.8 | 120.4 | 0.289 |
| qwen3.5-flash-02-23 | dsh | 0/10 | 9 | 1 | 435,236 | 0 | 5,352 | 14.9 | 106.7 | 71.0 | 0.297 |

## Open-response grades

Exact counts matches to the rounded panel mean. Accepted also includes marks backed by at least two evaluators. Mean absolute error (MAE) and bias use agent minus rounded panel mean in grade points. These measures cover only complete, valid CSVs. Different coverage limits comparisons. Time and total input plus output tokens are divided by all assigned responses, including failed attempts.

| Model | Harness | Pass | Execution errors | Missing CSV | Invalid CSV | Exact | Accepted | MAE | Bias | Tokens/response | Seconds/response |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | claude | 0/10 | 0 | 0 | 0 | 92/250 | 151/250 | 0.764 | +0.356 | 22,068.2 | 5.35 |
| deepseek-v4.1-flash-1017 | codex | 0/10 | 0 | 0 | 0 | 87/250 | 144/250 | 0.792 | +0.464 | 19,964.3 | 11.50 |
| deepseek-v4.1-flash-1017 | dsh | 0/10 | 0 | 0 | 0 | 93/250 | 153/250 | 0.760 | +0.432 | 32,525.2 | 7.11 |
| deepseek-v4.1-flash-1017 | hermes | 0/10 | 0 | 0 | 0 | 94/250 | 148/250 | 0.760 | +0.456 | 37,429.0 | 6.16 |
| deepseek-v4.1-flash-1017 | pi | 0/10 | 0 | 0 | 0 | 91/250 | 143/250 | 0.816 | +0.464 | 39,839.0 | 15.00 |
| qwen3.5-flash-02-23 | claude | 0/10 | 0 | 6 | 0 | 27/100 | 56/100 | 0.900 | +0.480 | 18,344.7 | 8.16 |
| qwen3.5-flash-02-23 | codex | 0/10 | 2 | 6 | 0 | 12/50 | 19/50 | 0.980 | +0.740 | 15,423.4 | 5.90 |
| qwen3.5-flash-02-23 | dsh | 0/10 | 0 | 1 | 4 | 21/125 | 56/125 | 1.112 | +0.888 | 18,552.3 | 6.37 |
| qwen3.5-flash-02-23 | hermes | 0/10 | 0 | 6 | 0 | 32/100 | 61/100 | 0.800 | +0.580 | 25,353.4 | 6.94 |
| qwen3.5-flash-02-23 | pi | 0/10 | 0 | 2 | 1 | 42/175 | 83/175 | 0.960 | +0.629 | 8,498.9 | 4.96 |
