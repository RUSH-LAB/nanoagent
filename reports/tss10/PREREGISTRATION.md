# Pre-registration: Bloom-compressed handbook on NanoAgent

Date: 2026-12-10, committed in fa43db7b0 at 01:15 +0530, before the main sweep started. This date line was added afterwards; nothing else in the file changed.

**Hypothesis.** Sending NanoAgent a policy handbook shortened by Bloom filters, instead of the whole handbook, cuts the
input tokens per run on the large handbooks without a loss of accuracy beyond 5 points.

**Arms** (one model, DeepSeek V4.1 Flash; one sweep). `nanoagent` is the flag off: the whole `policy.txt` in the prompt
(3 repeats). `nanoagent-bloom` is the flag on: the compressed `policy.txt` (3 repeats). The controls `nanoagent-air`
(only passages with air-travel terms) and `nanoagent-nohandbook` (no handbook) run once each, and `codex` once as the
reference. All 10 tasks, 10 cases each.

**Primary metrics.** (1) Accuracy: the verifier's verdict, a run that ended in an error counted as wrong. (2) Input
tokens per run, cached ones included. (3) Dollars per run, billed as the provider reports it, next to cold-equivalent
dollars (every token at list price, nothing cached), and billed dollars for repeat 1 alone.

**Guards.** Output and reasoning tokens, model calls, tool calls, latency, and the number of runs whose transcript shows
a tool call naming `policy.txt`. Errors are counted per arm.

**Analysis.** The unit is the case (100 pairs). For each case, d = flag-on accuracy minus flag-off accuracy over its
repeats. We report the mean d with a 95% bootstrap interval (10,000 resamples, cases resampled within each task, seed
580) and an exact two-sided sign test on the nonzero d. Input tokens: the paired geometric-mean ratio on/off per case
with a bootstrap interval, for the 7 large tasks (handbook of 3,500 words or more) and for all 10. Per-task numbers
are only described, never tested. Everything is computed by `make_comparison.py` beside this file.

**Margin.** -5 points. If the interval's lower end is above -5, we say the loss is smaller than 5 points. If the
interval straddles -5, we say: "no loss detected; a loss above 5 points is not ruled out". We never say "equal accuracy".

**A/A check.** The 3 small tasks (shipping, pharma, telecom) are under 3,500 words, so both arms send them byte-identical
text. Their accuracy difference and token ratio are the noise floor, reported separately.

**Fairness.** Both main arms run in one sweep. Pilot runs are moved out of `outputs/` before it, and the script refuses
runs of two harness versions. A run with a provider error is moved out and re-run once, in every arm alike, and the
number of such runs is reported.

**Seen before registering.** The offline gate: on all 100 cases the compressed handbooks keep every line that decides
the answer, at 79.4% of the words on the 7 large handbooks. The compressor's term lists and its veto were written with
that gate in view, so the gate is not an independent test; the paid runs are.

**One follow-up, declared now.** If flag on is 10 or more points below flag off, we report that result as it stands,
then make one further run, labelled exploratory, to look for the cause.
