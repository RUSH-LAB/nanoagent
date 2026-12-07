# Already-tried memory for web agents

Does a Bloom filter of (page state, action) pairs stop a browsing agent from repeating itself, and
what does it cost? The memory is the hook `nanoagent/hooks/already_tried.py`; the tasks are five
plugins whose simulated sites hide the traps a web agent falls into:

| Plugin | Task | Trap |
|---|---|---|
| [webmem-dead-end-loop](https://github.com/cccjoshua/webmem-dead-end-loop) | escape-dead-end-loop | pages whose Next step leads to each other |
| [webmem-broken-checkout](https://github.com/cccjoshua/webmem-broken-checkout) | complete-broken-checkout | buttons that fail every time |
| [webmem-noisy-catalog](https://github.com/cccjoshua/webmem-noisy-catalog) | find-catalog-sku | a Next page that loops back with new noise |
| [webmem-search-dead-links](https://github.com/cccjoshua/webmem-search-dead-links) | find-current-policy | dead results, a redirect ring and a decoy |
| [webmem-linear-signup](https://github.com/cccjoshua/webmem-linear-signup) | finish-linear-signup | none: the control |

Each verifier is deterministic code, and every page is rebuilt from the seed, so a run is judged
and its repeats counted without a model.

## Run it in RUSH Lab's terminal

The model and its gateway come from the terminal's `$RUSH_MODEL`, `$OPENAI_BASE_URL` and
`$OPENAI_API_KEY`; the agent keeps to RUSH Lab's own limits (6 steps, $0.10, 65,536 tokens).

```bash
git clone --depth 1 -b already-tried-memory https://github.com/cccjoshua/nanoagent && cd nanoagent
(cd nanoagent && uv sync)
# Step 1: the grid (5 conditions x 5 tasks x 5 seeds x 3 trials), then step 2 on what is recorded.
# It resumes where it stopped, and overrides run a part of it, e.g. Task 0 alone:
bash nanoagent/examples/already_tried_memory/runs/step1_run_grid.sh "run_conditions=[none]" "seeds=[1,2,3]" "trials=[1]"
# Step 2: tables and the main figure, in nanoagent/examples/already_tried_memory/outputs/step2_analyze/report/
bash nanoagent/examples/already_tried_memory/runs/step2_analyze.sh
```

| Step | What it writes |
|---|---|
| 1 `step1_run_grid` | `cells/<memory>/<plugin>/seed<S>/trial<T>/`: `cell.json`, `messages.json` (ATIF), `verdict.json` |
| 2 `step2_analyze` | `report/task0.md`, `summary.md` (success with Wilson intervals, tokens with bootstrap intervals), `paired.md` (each memory against none on the same cells), `cells.csv`, `figure.svg` |

## Memory conditions

| Name | Memory |
|---|---|
| none | no hook |
| exact | a Python set: never errs, the upper bound |
| bloom | Bloom filter, 1,024 bits, 4 hashes |
| bloom_small | Bloom filter, 64 bits, 3 hashes, so false positives show |
| bloom_block | bloom that refuses repeats and adds no notes, so it costs nothing where nothing repeats |
| bloom_persist | bloom, saved and carried from trial to trial of a seed: a retry skips what failed before |
