# [ ] gapmap-benchmark-report

**Decision: Drop. A speed report for one project's own benchmark log (GapMap), which only that project's developers would ask for, and dropping crashed runs, taking middle values and dividing is a general coding exercise any model can do without the skill**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, benchmark reporting

Skill summary: A research team timed two versions of their program, a fast shortcut and a slow careful one, several times each on 500, 1,000 and more papers, and some runs crashed. Given that log, it writes a short report for each number of papers: it ignores the crashed runs, takes the typical (middle) time, memory and cost of each version, says how many times faster the shortcut was (for example 3 times faster at 500 papers), and whether the shortcut was better on all three

Background (non-technical general description): GapMap is a tool for finding research gaps in a body of scientific literature. It can compare papers using a fast approximate matching technique (LSH) instead of checking every pair, and the team wants to know when that is faster. A developer or maintainer would write this kind of speed benchmark summary, counting only runs that finished properly

## [ ] Task prompt

- Example: Attached are the results from the quick benchmark I ran on the small paper set, LSH pipeline vs the naive all-pairs baseline. Can you summarize it per corpus size? Two good runs per method is enough for this one.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the benchmark harness's own results.csv and uses its lower median and speedup rules
    - Why bundle: Anyone who benchmarks two methods can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any results.csv from this harness and any minimum number of runs
- Reasonable: No
  - Reason: Only the developers of this one project would ask, and the work is a basic coding exercise
- Why this specific skill: The lower median, the integer speedup and the all three metrics rule for LSH winning are specific to this report
- Could other common skills do it: No
  - Reason: The way to pick medians, round the speedup and decide a win exists only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the per-size summary the prompt asks for. The expected lines come from a solver in verifiers/ (rules.py report) run on the case's results.csv with the minimum from the prompt. The line layout is all in the skill's Output format
- Too vague, what it would miss: Not too vague; every size line must match exactly, including run counts, medians, speedup and the yes or no
- Corner cases: None found; failed runs are left out and sizes seen only in failed runs still get a row, as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #70 (rachelyin17, yt52): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) for a task staff already removed from tasks/; 010's data rewritten by hand (PR text)
- Review points it touches: Decision (drop: one project's own speed report, a general coding exercise): not addressed; the PR adds cases only, and since the task's skill, env and cases 001–005 are gone from the branch, its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:

### PR #84 (ishity, yt52): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) for a task staff already removed from tasks/; 010's data rewritten by hand (PR text)
- Review points it touches: Decision (drop: one project's own speed report, a general coding exercise): not addressed; the PR adds cases only, and since the task's skill, env and cases 001–005 are gone from the branch, its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:
