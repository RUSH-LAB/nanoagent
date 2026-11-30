# `@nanoagent/pi-runner`

pi's runner for the benchmark. It runs `@earendil-works/pi-agent-core` behind the JSONL runner protocol that `nanoagent.harness.subprocess` speaks. Build it with `npm ci && npm run build`. Step 2 starts it as `node js/pi-runner/dist/index.js` (see `examples/benchmark/configs/step2_single_run.yaml`).
