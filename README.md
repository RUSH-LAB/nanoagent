# Student plugin benchmark

Benchmarks the plugin tasks students submitted to RUSH with five coding CLI agents: `claude`, `codex`, `hermes`, `pi` and `dsh`. Each plugin's own verifier judges every answer.

- `tasks/<plugin>/`: each plugin's latest package from the RUSH marketplace. `package.tar.gz` is the package and `package.json` holds its `version` and `sha256`. Every run checks the package against that SHA-256 before unpacking it.
- `benchmark/examples/benchmark/`: the benchmark, in steps.
  1. `step1_make_cases`: one case per plugin task. It checks existing cases files without a model and proposes new ones with one.
  2. `step2_single_run`: one harness on one case.
  3. `step3_batch_runs`: every harness on every case, side by side.
  4. `step4_report`: the report, as `report.json` and a static page.
- `benchmark/src/taskbench/`: what the steps run on. That is plugin loading, the sandbox and verifier, the harness runners, the profiler and ATIF trajectories.
- `benchmark/js/pi-runner/`: pi's runner.

## Setup

```bash
cd benchmark
uv sync --extra dev                       # add --extra hermes for the hermes harness
(cd js/pi-runner && npm ci && npm run build)
```

Put `OPENROUTER_API_KEY=...` in `.env` at the repository root. The run scripts read it from there.

## Run

```bash
bash benchmark/examples/benchmark/runs/step3_batch_runs.sh 'plugins=[bill-split]' 'harnesses=[pi]'
bash benchmark/examples/benchmark/runs/step4_report.sh
bash benchmark/examples/benchmark/runs/run_all.sh     # steps 1, 3 and 4, resumably
```

Runs go to `benchmark/examples/benchmark/outputs/`, which git ignores.
