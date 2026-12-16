# Reducing repeated work for teaching-assistant agents

Casey Fan (cf57) and Yu-Ching Shen (ys121) · [Joint report](report.pdf)

## Build the PDF

From the repository root, run `latexmk -cd -pdf -halt-on-error reports/cf57/report.tex`. The checked-in tables and plots suffice. The PDF covers the five grading tasks and five automata quizzes.

## Reproduce the experiments

Combine the companion task and harness branches before running `bash install.sh`. Setup verifies and installs the NYSED inputs locally using `reports/cf57/fetch_ela.py` and `reports/cf57/prepare_digitization.py`. These paths supersede the original setup paths in the frozen task attribution files.

- Part I uses the [exam task versions](tasks.md), [reference settings](report.yaml) and [grading variants](analysis.yaml). Follow the [sweeps and generation commands](experiments.md). Run `uv run reports/cf57/format_tables.py` after regenerating the grading measurements.
- Part II uses the aggregate tables and figures supplied by ys121 in `automata/` and `tables/quiz-*.tex`. The original per-run transcripts are unavailable here. The comparison commands appear below.
- Both parts use benchmark 0.6.2. The harness contribution registers Qwen 3.5 Flash via Alibaba in `benchmark/run.py` and `benchmark/config.yaml`. DeepSeek settings are unchanged.

## Crossover data

The 300 rows in cases.csv include 100 original first trials from attempts.csv (Pi and pi-combined on the five exams) and 200 new attempts. The original ys121 aggregate results are separate. Rows retain the first attempt, including errors. Section 8 also compares the same 47 quiz cases after excluding the union of cases with an execution error. Tool use counts transcript calls whose name starts with mcp__. All timings are seconds and costs are USD.

## Recompute from local outputs

The crossover used the grading harnesses from fancasey/nanoagent at 6956b7f with these additional trees. Keep the original exam and quiz attachments. No grading or quiz code was changed.

| Source | Commit | Paths |
| --- | --- | --- |
| fancasey/nanoagent | b405a2465f19b569712064074f5cd3fdce4145c5 | tasks/{exam-digitization,noisy-mcq-grading,semantic-open-grading,regents-algebra-grading,regents-ela-grading} |
| ys121-ru/nanoagent | adb27f68931e122379f67e8e10ff22e8adc616f8 | tasks/{dfa,regex,cfg,pumping,tm}-quiz |
| ys121-ru/nanoagent | ae697d65fd8bfcf70111321c226a253abbbd59a3 | harnesses/pi-automata |

With those files present and tracked, run `uv run reports/cf57/make_tables.py` from the root. It requires the original outputs directory, which contains private transcripts and is excluded from the source bundle. The report itself builds without those outputs.

## Sweep commands

These commands incur provider charges for missing results. Each uses the default DeepSeek model and one attempt per case.

```bash
./run.sh sweep 'tasks=[exam-digitization,noisy-mcq-grading,semantic-open-grading,regents-algebra-grading,regents-ela-grading]' 'harnesses=[pi-automata]' max_parallel=4
for harness in pi-combined pi pi-context; do
  ./run.sh sweep 'tasks=[dfa-quiz,regex-quiz,cfg-quiz,pumping-quiz,tm-quiz]' "harnesses=[$harness]" max_parallel=3
done
```

## Network retries

The audit ledger cases.csv retains the two interrupted requests. The primary quiz table counts both interruptions as failures. The two successful retries in retries.csv appear only in the sensitivity discussion. Only these two cases were rerun. The baseline DFA timeout remains in the primary analysis.

```bash
./run.sh run task=pumping-quiz "case='008'" harness=pi-context model=deepseek/deepseek-v4.1-flash-1017 repeats=2
./run.sh run task=tm-quiz "case='005'" harness=pi-context model=deepseek/deepseek-v4.1-flash-1017 repeats=2
```

## Original Part II comparison

The Section 8 automata tables use ys121's three trials per case on each model. The original sweep used the following settings. Each model is compared separately.

```bash
for model in deepseek/deepseek-v4.1-flash-1017 qwen/qwen3.5-flash-02-23; do
  ./run.sh sweep 'tasks=[dfa-quiz,regex-quiz,pumping-quiz,cfg-quiz,tm-quiz]' 'harnesses=[pi,pi-automata]' "models=[$model]" repeats=3 max_parallel=4
done
```
