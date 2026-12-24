# Exam processing and grading · December 12, 2026

The five tasks in [report.yaml](report.yaml) represent distinct classroom jobs. Selection follows the kind of work and the evidence a grader has. Keep the inputs, prompts, skills and verifiers fixed across comparisons. Record any revision separately and start its comparisons from new baselines. The open-response scoring rule was revised after the first Codex pilot.

| Task | Benchmark hash | Scope | Prior exposure |
|---|---|---|---|
| exam-digitization | f1c7794f | Assemble a question bank with page proofs and local reading links | Five MIT cases carried over from the pilot. Five new Regents cases. |
| noisy-mcq-grading | 11c277cd | Reconcile recorded choices with the printed options and key | Original rosters 001–005 piloted. New assessments 006–010. |
| semantic-open-grading | 894e9413 | Grade five criteria per response with two marked calibration questions | All 60 answers previously piloted. The revised split scores 50 and supplies 10 as examples. |
| regents-algebra-grading | be7a9761 | Assign raw credit to handwritten math work and total each batch | New questions and papers in 006–010 from previously used exam sessions. |
| regents-ela-grading | b1bad30d | Rate argument essays and text analyses and tabulate levels by part | Cases 006–010 introduce June and August 2024 and January 2025. |

All ten cases (001–010) form the evaluation set for each task. Compare each variant with Pi on the same cases.

## Open-response revision

The earlier Codex pilot exposed a limitation of requiring exact agreement with a rounded mean despite disagreement among evaluators. This revision is a separate task contribution. The pilot informed the scoring design, so the new split does not establish performance on unseen data.

Every case receives the same [calibration packet](../../tasks/semantic-open-grading/use-cases/files/001/calibration.json). It pairs an algorithm exercise (NQ002, traversal) with a conceptual one (NQ004, recursion). Each has the original rubric, model answer, five student responses and five anonymized human votes per criterion. These are examples from the same dataset, with no claim about the year. Cases 002 and 003 now ask only about pointers and node insertion respectively. No calibration question or answer text appears among the ten scored questions.

A score passes if it equals the nearest integer to the five-vote mean or at least two evaluators independently assigned that level. With votes of 2, 2, 3, 3 and 4, the accepted scores are 2 and 3. Every criterion and the entire CSV structure must pass. The verifier supplies the highest allowed score per cell as one valid example so the standard one-digit increment produces an invalid mark. Exact agreement, signed error and absolute error continue to use the rounded mean.

Offline checks covered each possible level for all 250 scored criteria. They accepted 401 of 1,000 possible choices and rejected 599, with a single accepted score for every unanimous decision. These counts measure the rule, not model performance.

Use only the revised runs for this task in Task 0. Run `uv run reports/cf57/panel_metrics.py` on complete new runs to report both exact and accepted agreement, absolute error, bias, tokens and time per response. Do not attribute changes in packet success solely to calibration because both packet composition and scoring changed.

## Digitization revision

The [source notes](../../tasks/exam-digitization/ATTRIBUTION.md) identify the local inputs and reuse restrictions. The split is fixed by case ID. Prior results on version `7390a5f5` do not measure the revised task.

| Cases | Material |
|---|---|
| 001, 002, 004, 005, 009 | MIT probability, rejection graphs, multipage questions, numerical tables and OCR correction |
| 003 | Regents Algebra I multiple choice with a score table |
| 006 | Regents Algebra II multipart modeling with a graph grid on the continuation page |
| 007 | Regents Geometry triangle and candle diagrams |
| 008 | Regents ELA questions linked to a local four-page packet |
| 010 | Regents Biology investigation with six linked questions and their stimuli |

Cases 002, 003, 006, 007 and 010 require the supplied proof tool’s exact PDF output. Their 11 pages rendered identically to the originals at 1.5× scale in offline validation. Missing proofs and modified graphics were rejected. Case 008 checks both the page references and the linked file. Keep generated material local.

## Offline verification

Run from the repository root with dependencies installed. Git must track the task files for hashing. Regents PDFs are excluded from Git. Setup verifies the grading [booklets](fetch_ela.py) and [digitization inputs](prepare_digitization.py), including the ELA excerpt. The first setup downloads missing sources. Subsequent runs can use the verified cache. The stock checker accepts five cases. The commands below extend only the expected IDs in memory, following the ten-case requirement in the [announcement](../../announcement/final-project.md).

```bash
uv run reports/cf57/fetch_ela.py
uv run reports/cf57/prepare_digitization.py
uv run ruff check .
uv run python - <<'PY'
import re
import sys
from pathlib import Path
sys.path.insert(0, "benchmark")
import check, plugins

check.CASES = [f"{i:03}" for i in range(1, 11)]
record = Path("reports/cf57/tasks.md").read_text()
versions = dict(re.findall(r"^\| ([a-z-]+) \| ([0-9a-f]{8}) \|", record, re.M))
if len(versions) != 5:
    raise ValueError("Expected five frozen task versions")
for task, version in versions.items():
    if plugins.task_code_hash(task) != version:
        raise ValueError(f"Task changed since freeze: {task}")
    if problems := check.check(task):
        raise ValueError((task, problems))
PY
```

All 50 reference answers passed and all 50 single-value mutations failed. The original five-case checks passed before extension. The open-response task has 50 calibration criterion records and 250 scored ones. The two Regents tasks have 45 and 95 distinct response pages respectively.

## Codex difficulty pilot

This pilot used the earlier open-response version `b1054db8`. On benchmark 0.6.2, Codex 0.167.0 completed ten cases per frozen task using DeepSeek V4.1 Flash 1017 through Nebius. All 50 runs finished without execution errors. The cost was $1.2832. All five tasks exceed the [hard threshold](../../announcement/final-project.md) of four mean tool calls. Passes count entire cases, so a single mismatched mark fails a grading packet.

| Task | Mean calls | Cases passed | Median seconds | Cost (USD) |
|---|---:|---:|---:|---:|
| Digitization | 10.8 | 10/10 | 18.0 | 0.1360 |
| Noisy MCQ | 6.3 | 9/10 | 18.5 | 0.1272 |
| Open response | 4.6 | 0/10 | 21.8 | 0.1371 |
| Algebra II | 38.2 | 2/10 | 115.3 | 0.5276 |
| ELA | 16.2 | 2/10 | 60.3 | 0.3553 |

```bash
./run.sh sweep 'tasks=[exam-digitization,noisy-mcq-grading,semantic-open-grading,regents-algebra-grading,regents-ela-grading]' 'harnesses=[codex]' max_parallel=3 repeats=1
```

The [MIT-only pilot](digitization.md) belongs to an earlier version. Only the 40 runs on unchanged tasks are eligible for the current Codex and DeepSeek portion of Task 0.

### Revised open-response pilot

Codex 0.167.0 with DeepSeek V4.1 Flash 1017 completed all ten cases of version `894e9413` without execution errors. Mean tool calls were 5.9 (hard), median time was 56.4 seconds and cost was $0.2594. No packet passed all 25 criteria. The ten new runs and the 40 unchanged runs cover the Codex and DeepSeek portion of Task 0.

```bash
./run.sh sweep 'tasks=[semantic-open-grading]' 'harnesses=[codex]' max_parallel=3 repeats=1
uv run reports/cf57/panel_metrics.py
```

For an exploratory comparison, filter the earlier predictions by response ID to the 50 answers still graded and apply the revised acceptance rule to both sets. This excludes traversal and recursion from both denominators.

| Run | Exact mean | Accepted | All five accepted | Mean absolute error | Bias |
|---|---:|---:|---:|---:|---:|
| Earlier pilot, matched subset | 84/250 | 148/250 | 8/50 | 0.792 | +0.440 |
| Revised pilot | 87/250 | 144/250 | 7/50 | 0.792 | +0.464 |

The revised runs averaged 19,964.3 tokens including cached input and 11.50 seconds per response. The two pilots differ in prompts and packet composition as well as access to examples. A single run per case cannot isolate the effect of calibration.

### Historical open-response pilot diagnosis

All ten CSVs had valid headers, IDs, row order and marks. The saved inputs matched the task files. Replaying the deterministic verifier reproduced every verdict. All 300 targets matched the supplied DSA-RubricEval NLP CSV after joining by question, student and criterion. The source response texts also matched after whitespace normalization.

| Unit | Exact matches |
|---|---:|
| Single rubric criterion | 100/300 |
| Response with all five criteria correct | 1/60 |
| Packet with every response correct | 0/10 |

The model scored 151 criteria above the panel and 49 below. It awarded 125 top marks compared with 29 in the rounded panel ratings. Mean signed error was +0.463 and mean absolute error was 0.803 on the 1–4 scale. Predicting 2 everywhere would match 143/300 with mean absolute error 0.620. This is a retrospective diagnostic using the pooled score distribution. It does not demonstrate a grading strategy that generalizes.

For context, each evaluator matched the other four evaluators’ rounded mean in 47.6% of 1,500 comparisons, rounding half points up. This differs from the five-person target used for the model. All five evaluators agreed on only 21/300 marks.

Across these ten cases, 381,568 of 432,877 input tokens were cached. Output accounted for $0.1194 of the $0.1371 total (99,530 output tokens including 85,602 reasoning tokens). Tools took 2.56 seconds of 216.73 summed run seconds. The median case took 21.8 seconds.

Keep the official packet verdict for Task 0. Report criterion agreement, absolute error and signed error alongside it for every harness. Pair quality with time and tokens per response. Treat this analysis as exploratory because it includes evaluation packets.

### Historical supplementary agreement with the panel

Give credit on a criterion for the rounded panel mean or a score chosen by at least two of five evaluators. For example, with votes of 2, 2, 3, 3 and 4, both 2 and 3 qualify. A lone 4 does not. This exploratory rule was chosen after the pilot. Apply it unchanged to all comparisons.

Codex matched 180/300 criteria (60.0%) under this rule, including 80 beyond the exact target. An always-2 prediction matched 164/300 (54.7%). Even with this allowance, only 12/60 responses matched on all five criteria and no packet matched in full. Report the criterion measure alongside exact agreement and error. The pilot used 8,873.5 tokens and 3.61 seconds per student response, dividing total input including cached tokens, output and elapsed run time across all 60 responses.
