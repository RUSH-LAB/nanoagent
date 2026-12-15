# Pi grading experiment

Read [report.pdf](report.pdf) for the five exam tasks in Part I. The [case ledger](attempts.csv) contains raw numeric measurements, tool use and the first failure reason. It excludes transcripts and exam content.

## Reproduce

Run from the repository root with the pinned Node and uv versions, the task contribution, and the OpenRouter key configured as in the course instructions. Review the [task freeze](tasks.md) and [Task 0 record](reference.md) first. The ledger and report require matching task files and locally recorded runs. A fresh sweep incurs provider charges. The benchmark skips completed trials of the same versions.

Each harness folder must be tracked by Git for versioning. The benchmark hashes and mounts each variant independently, so common MCP files are intentionally identical local copies. The local check compares their bytes. To change shared code, edit the combined version and copy it to the corresponding variants before running any sweeps.

```bash
bash install.sh
uv run ruff check .
tasks='tasks=[exam-digitization,noisy-mcq-grading,semantic-open-grading,regents-algebra-grading,regents-ela-grading]'
./run.sh sweep "$tasks" 'harnesses=[claude,codex,hermes,pi,dsh]' 'models=[deepseek/deepseek-v4.1-flash-1017,qwen/qwen3.5-flash-02-23]' max_parallel=3
./run.sh sweep 'tasks=[exam-digitization]' 'harnesses=[pi,pi-context]' max_parallel=3
./run.sh sweep 'tasks=[noisy-mcq-grading]' 'harnesses=[pi-direct,pi-cache,pi-bloom]' repeats=3 max_parallel=4
./run.sh sweep 'tasks=[semantic-open-grading]' 'harnesses=[pi-lsh]' max_parallel=1
./run.sh sweep "$tasks" 'harnesses=[pi-combined]' max_parallel=3
./run.sh sweep 'tasks=[noisy-mcq-grading,exam-digitization]' 'harnesses=[pi]' repeats=3 max_parallel=1
./run.sh sweep 'tasks=[semantic-open-grading]' 'harnesses=[pi-order]' max_parallel=2
./run.sh sweep 'tasks=[exam-digitization]' 'harnesses=[pi-context,pi-combined]' repeats=3 max_parallel=2
./run.sh sweep 'tasks=[noisy-mcq-grading]' 'harnesses=[pi-combined]' repeats=3 max_parallel=1
./run.sh sweep 'tasks=[semantic-open-grading]' 'harnesses=[pi-order,pi-lsh]' repeats=3 max_parallel=3
./run.sh sweep 'tasks=[exam-digitization,regents-ela-grading]' 'harnesses=[pi,pi-context,pi-context-bloom,pi-context-index]' max_parallel=2
./run.sh sweep 'tasks=[semantic-open-grading]' 'harnesses=[pi]' repeats=3 max_parallel=4
uv run --with matplotlib reports/cf57/make_numbers.py
uv run --with matplotlib reports/cf57/make_analysis.py
uv run reports/cf57/format_tables.py
latexmk -cd -pdf -halt-on-error reports/cf57/report.tex
latexmk -cd -c reports/cf57/report.tex
```

The comparisons use the first model in [report.yaml](report.yaml). [analysis.yaml](analysis.yaml) defines matched variants and the repeated subset. Results require all cases, including failed trials. Times in the CSV are seconds. Input includes cached input, and output includes reasoning where reported. The per-run cost is in USD. Variant calls are recorded by name, including unsuccessful invocations. A blank entry means no added tool call was observed for a variant. Reference harnesses have no added tools. Concurrency changes what the provider can reserve, so sequential reproduction may require a lower max_parallel as credit falls.

The optional CPU diagnostic (`uv run reports/cf57/mechanisms.py`) rotates four scoring modes over the same ten rosters. Each iteration writes to a temporary workspace. It checks every resulting file against the course verifier outside the timed section. It also checks the response multiset after grouping. The local timings depend on hardware and load. Local timing measurements are excluded from the report.

## PDF retrieval

The [search ledger](searches.csv) records the original regex calls from pi-context and pi-combined on digitization, plus pi-combined on ELA. The replay reads their transcripts and workspace PDFs using the run IDs in attempts.csv. For this separate diagnostic, run `uv run --with pypdf==7.3.0 reports/cf57/retrieval.py` after generating the case ledger. The new ELA context runs and both indexed variants are excluded from the offline query set to keep the same queries for all comparisons. The separate live comparison uses each harness's first run on each case. The pdf_searches column counts regex calls, excluding direct page selection and previews.

Both variants use the task's pinned Python environment and the CPython regex parser. The local scan, inverted index and Bloom screen must return the exact recorded text. A missing match or changed snippet stops the replay. Retained size counts the Python index container and its distinct contents, excluding common PDF bytes, extracted text and temporary allocations. Warm search includes regex analysis, screening, verification and snippet formatting. Construction excludes PDF extraction. The recorded timings depend on hardware and load. Some booklet fonts produce pypdf warnings about optional fontTools support in the original task environment.

The two extra Pi runs on each open-response case bring Pi, original-order and LSH to three trials each.

## Reading the paired tables

The absolute tables show a mean and median across all attempts for each row group, plus the total recorded cost. For paired percentages, match model, task version and case. Calculate 100 × (1 − variant / baseline) before taking the median across cases. Positive numbers mean lower use. The primary comparison uses the first trial. For repeated comparisons, first average each case's trials within a harness. Never pair unmatched trials. When every baseline value is zero the percentage is undefined, shown as a dash. Unsuccessful runs and outliers remain in the data.

The PDF replay pairs identical searches using the recorded per-query timing medians. The CPU comparison pairs local scoring modes within a timing round. The live run ledger is independent of both timing measurements.
