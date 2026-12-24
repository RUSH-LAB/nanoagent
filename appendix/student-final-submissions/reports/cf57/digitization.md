# Historical MIT-only digitization pilot

These results apply to the earlier MIT-only benchmark. See the [current task freeze](tasks.md) for the five MIT and five Regents cases.

A teacher building a question bank needs intact items, even when answer choices spill onto another page or two sections reuse a number. The [new task](../../tasks/exam-digitization/skill/build-question-bank/SKILL.md) varies how much of a booklet is relevant and how much structure has to survive extraction. The [five MIT OCW documents](../../tasks/exam-digitization/ATTRIBUTION.md) are available for noncommercial reuse with attribution and share-alike terms. Case 009 uses a rendered page with four simulated errors in the accompanying draft. It tests proofreading, not handwriting recognition.

We ran Codex 0.167.0 with DeepSeek V4.1 Flash 1017 once per case on benchmark 0.6.2. The comparison uses the earlier Task 0 Codex runs on the same model. The two sets have different inputs, so differences describe workload and cannot establish a harness improvement. Input includes cached tokens. Seconds are elapsed per run. Costs are the sums reported by the benchmark.

| Workload and task hash | Correct | Mean tools | Mean input | Mean cached | Mean output | Mean seconds | Total USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original transcription (d5cca023) | 7/10 | 5.9 | 51,899 | 45,120 | 5,288 | 22.4 | 0.0865 |
| Digitization (7390a5f5) | 10/10 | 10.2 | 143,498 | 128,410 | 7,312 | 25.0 | 0.1407 |

| Case | Extraction challenge | Correct | Tools | Input | Seconds |
|---|---|---|---:|---:|---:|
| 001 | Two routine items | Yes | 7 | 64,771 | 16.3 |
| 002 | Graph labels | Yes | 20 | 378,683 | 60.9 |
| 003 | Overlapping numbering | Yes | 5 | 70,123 | 15.6 |
| 004 | Contest question across pages | Yes | 9 | 102,247 | 26.8 |
| 005 | 500 simulated values | Yes | 9 | 136,410 | 22.0 |
| 006 | Shared setup and continuation | Yes | 6 | 60,719 | 14.7 |
| 007 | Three distant selections | Yes | 7 | 114,418 | 14.8 |
| 008 | Similar versions in two files | Yes | 8 | 91,983 | 19.6 |
| 009 | Scan proofreading | Yes | 15 | 150,735 | 25.7 |
| 010 | All 13 long problems | Yes | 16 | 264,891 | 33.6 |

The first pilot (17c5a401, $0.1420) returned 9/10. Its sole rejection was a verifier error. In Problem 3 on final exam page 8, PDF extraction moved a formula before the (e) marker. Requiring the marker at the start of the line dropped a real part. After allowing a leading formula, all ten saved outputs passed. The table uses a fresh run with the clarified rule. For all ten cases the deterministic checker accepted reference answers and rejected a one-value mutation. The stock checker expects five cases, so the ten-case check extended its expected ID list in memory.

Both tasks exceed the [hard threshold](../../announcement/final-project.md) of four mean tool calls. The new cases give us more room to reduce work at fixed accuracy. Even excluding the graph case, they averaged 9.1 calls. Inspecting two graph questions took more calls than importing thirteen long problems. In the first pilot, the agent investigated the graph's vector labels after extracting the page. Repeated tool interactions carry earlier context forward, which helps explain why input grew 2.8-fold while elapsed time rose only 11%. About 89% of the new input was cached. This is provider caching, separate from any proposed answer cache.

For a matched experiment, try a page index that returns candidate page numbers and extracts each relevant span once. Include adjacent pages when a question continues. Test sparse selection against full-section import, where indexing may add work. Measure uncached input, cost, time and exact correctness together. A perfect ten-case pilot gives no evidence of accuracy gains and gives little precision about rare errors. The scan alone took five calls in the first run and fifteen in the second, so repeat paired trials before attributing savings to a tool.
