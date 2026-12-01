# Tasks left out of the benchmark

Each student submission becomes a task in `tasks/` only when every agent can be judged fairly by deterministic code. These are left out, each with its reason; the full reason is also the `bug` of its `cases/<p>.json`.

## Not verifiable by design

| Task | Why |
|---|---|
| `dep-upgrade` | The student's verifier trusts a judgement file that only the plugin's judge writes after installing the upgraded dependency, building the project and running its test suite. |
| `issue-repro` | The student's verifier needs a live repository checkout with its installed environment, and a judge that runs the project's tests and fetches the upstream fix over the network. |
| `code-optimize` | The student's verifier compiles the agent's C++ and benchmarks it against a baseline by wall-clock timing, so the verdict depends on the machine and its load. |
