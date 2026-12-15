<!--
Section 8 for James Vescovo, jv88. Keep this note out of the report.
The accompanying section8.tex renders the same draft from the report's macros. Use one version.
Load numbers.tex, failure_numbers.tex, mechanism_numbers.tex and assembly_numbers.tex in the preamble. Keep main_plot.pdf and paired_plot.pdf from the report preparation archive. Use automatic figure and table numbering. Include each figure once.
The two quantities for the planned check excluding SQL cases 001 and 003, RetainedInputSaved and RetainedInputPercent, are written to assembly_numbers.tex by assembly.py, with make_numbers.py's paired method on the same three trials of the remaining cases; the saving matches that check's row in sensitivity.tex. The sign of a percentage written as a reduction is implicit. Differences and percentages use unrounded values. The file-group comparison reverses the sign.
-->

## 8. Experimental Results

I compared all three Pi configurations using DeepSeek V4.1 Flash through Nebius. All 450 runs passed their task verifiers. With the briefing tool and the added instruction, Pi averaged 3.43 model calls per run, compared with 4.27 with the instruction alone and 4.81 with unmodified Pi. Offering the tool saved an additional 0.83 calls per run beyond the instruction alone.

**Results across all three trials on DeepSeek**

| Configuration | Correct | Calls | Mean input | Median input | Cost | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| `pi` | 150/150 | 4.81 | 30,824 | 12,922.5 | $0.00448 | 11.75 |
| `pi-prompt` | 150/150 | 4.27 | 19,644 | 12,484.5 | $0.00391 | 9.21 |
| `pi-briefing` | 150/150 | 3.43 | 16,868 | 10,025.5 | $0.00374 | 8.44 |

*Calls, cost, and latency are means per run. Input includes cached tokens. I calculated differences before rounding.*

Compared with unmodified Pi, `pi-briefing` used fewer model calls in 49 of 50 cases and fewer input tokens in 44. Mean input fell by 45.3%, but two SQL cases accounted for much of that reduction. Across cases, the median paired difference was −3,242.2 input tokens.

*Accuracy, mean model calls, and input tokens by task. Each configuration ran 30 times per task. In the bottom panel, colored markers show means and black lines show medians on a logarithmic scale.*  
[Figure file](main_plot.pdf)

### 8.1 Results by Task

Both modifications maintained Pi’s observed accuracy. Since Pi passed every case, the experiment could only detect a loss in accuracy. I report the results for each task descriptively. The confidence intervals in Section 8.2 cover all five tasks combined.

**Mean model calls and input tokens per run**

| Task | Pi calls | Prompt calls | Briefing calls | Pi input | Prompt input | Briefing input |
|---|---:|---:|---:|---:|---:|---:|
| SQL Query Repair | 7.47 | 5.93 | 4.93 | 98,835 | 47,527 | 41,387 |
| Invoice Reconciliation | 4.17 | 3.90 | 3.07 | 12,009 | 11,398 | 9,114 |
| JSON Schema Migration | 5.13 | 4.77 | 3.83 | 20,503 | 18,649 | 15,725 |
| Dependency Ordering | 3.47 | 3.30 | 2.73 | 8,942 | 8,273 | 7,438 |
| Log Failure Detection | 3.83 | 3.43 | 2.60 | 13,833 | 12,371 | 10,673 |

#### SQL Query Repair

SQL Query Repair had the largest reduction in model calls. The briefing saved 2.53 calls per run compared with Pi and 1.00 compared with the instruction alone. In case 009, the agent saw the query and database schemas after the first call in all three briefing trials. It still had to inspect the rows to check the data.

Across all three trials combined, mean input fell by 58.1%, while median input fell from 20,173.0 to 17,026.5 tokens. In trials 2 and 3 alone, the briefing used 83.0% more input than Pi. The longest searches occurred in different trials for Pi and the briefing.

#### Invoice Reconciliation

Each invoice case required the agent to compare records across small files. The briefing let the agent read the files together, reducing initial inspection from 2.17 to 1.07 calls on average. Both model calls and input tokens fell in all ten cases compared with Pi. The instruction alone reduced mean input by 5.1%, while the briefing reduced it by 24.1%.

#### JSON Schema Migration

With the briefing, initial inspection took one model call on average. The agent still had to transform the records and save the new file. Mean input fell by 23.3% compared with Pi, while mean output changed little, from 1,982 to 1,939 tokens. This helps explain why the cost per run fell only from $0.00425 to $0.00410.

#### Dependency Ordering

Pi already averaged just 3.47 calls per run, leaving less room to reduce them. The briefing used fewer calls in nine cases, but input increased in three. In case 009, the agent saw both the workflow and the patch after the first call in every briefing trial. It still had to determine how the patch changed the job order. The total calls varied from six in the first trial to two in each later trial.

#### Log Failure Detection

The briefing reduced mean model calls by 32.2% compared with Pi. In case 010, the log exceeded the briefing’s size limit. The agent read the omitted log separately in each trial. The instruction alone cost slightly less per run than the briefing ($0.00406 versus $0.00411), even though it required more model calls.

### 8.2 How Consistent Were the Savings?

Across all three trials, the briefing reduced mean model calls by 28.7% and mean input by 45.3% compared with Pi. Both met my criteria in Section 7. Adding the tool to the instruction reduced model calls further. For input tokens, the interval for that comparison included zero.

**Mean paired differences per run and 95% bootstrap intervals**

| Comparison | Model calls | Input tokens |
|---|---:|---:|
| Briefing − Pi | −1.38 [−1.79, −1.07] | −13,957 [−30,886, −2,830] |
| Prompt − Pi | −0.55 [−1.03, −0.23] | −11,180 [−30,250, −856] |
| Briefing − prompt | −0.83 [−1.11, −0.56] | −2,776 [−16,690, +10,066] |

*Each difference subtracts the second configuration from the first. Negative values indicate fewer calls or tokens. Filled circles include all trials. Open circles include trials 2 and 3 only.*  
[Figure file](paired_plot.pdf)

#### Model calls

The briefing averaged 3.40, 3.40, and 3.50 calls in the three trials. In trials 2 and 3, it still saved 1.09 calls per run compared with Pi and 0.96 compared with the instruction alone. The 95% interval for that additional saving was 0.56 to 1.37 calls. The difference between the instruction alone and Pi was inconclusive in those trials.

#### Input tokens

In trial 1, Pi searched outside the workspace in SQL cases 001 and 003. In trial 3, `pi-prompt` made a similarly long search in case 003 and `pi-briefing` in case 001. In a post hoc calculation, these two cases accounted for 78% of the mean input reduction. In the planned check excluding both cases from every configuration, the briefing saved 3,207 tokens per run (21.6%) compared with Pi.

In trials 2 and 3 alone, the briefing used fewer tokens in 41 of 50 cases. Even so, its mean input was 2,202 tokens higher than Pi’s. The 95% interval ranged from −4,878 to +15,011 tokens. The median paired difference was still −3,285.8 tokens. A few long runs could reverse the mean even when most cases used fewer tokens.

### 8.3 Where the Agent Saved Calls

Initial inspection accounted for most of the change. It took 1.11 fewer model calls per run with the briefing, out of an overall reduction of 1.38 calls. The number of calls after inspection did not increase on average. I did not calculate a confidence interval for those later calls.

**How the agent inspected the workspace**

| Measure | Pi | Prompt | Briefing |
|---|---:|---:|---:|
| Mean initial inspection calls | 2.35 | 2.18 | 1.24 |
| Mean subsequent calls | 2.46 | 2.09 | 2.19 |
| Runs that opened the skill | 150 | 150 | 150 |
| Runs that read a file again | 6 | 4 | 8 |
| Runs with all texts and schemas visible after call one | 0 | 0 | 143 |

The agent used the tool on its first call in 146 of 150 runs. I included all four runs in which it went unused. In my exploratory check, the first call displayed all starting text files and database schemas in 143 briefing runs and in none of the other runs. This measure excludes database rows. The agent could use the displayed information on its next call.

### 8.4 Did Cases with More Files Benefit More?

I predicted larger savings when the agent needed several inspections. I used the number of starting files to approximate that need. Here, I calculated savings by subtracting `pi-briefing` from Pi, so positive values indicate savings.

**Savings per run compared with Pi**

| Measure | Several files (28) | One file (22) | Gap | 95% interval for gap |
|---|---:|---:|---:|---:|
| Model calls | +1.63 | +1.06 | +0.57 | +0.01 to +1.28 |
| Input tokens | +22,787 | +2,718 | +20,070 | +193 to +49,831 |

Both intervals narrowly excluded zero, supporting my prediction across all trials. Both included zero when I used only trials 2 and 3. In a post hoc check, I removed SQL cases 001 and 003 and again found no clear advantage for cases with several files. A single command can read several small files, while one large log may require several inspections. File count was a weak predictor of the savings.

### 8.5 Cost and Latency

Of the 13,957 input tokens saved per run compared with Pi, 13,249 were cached. DeepSeek charged much less for cached input, so reducing total input had a smaller effect on cost. Mean cost fell by 16.6%. Mean output also fell from 1,950 to 1,574 tokens per run.

With the briefing, the agent finished 3.31 seconds sooner on average than with Pi. In trials 2 and 3, the intervals for both cost and latency included zero. Compared with the instruction alone, the tool’s effect on cost, latency, and output was inconclusive. Provider speed varied, and Pi’s first trial ran earlier. My computer ran on battery for part of trial 2, affecting an equal number of runs in each configuration. These conditions limit what I can conclude about latency.
