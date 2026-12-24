# Student pull requests

The pull requests of RUSH-LAB/nanoagent and what became of each, as of 2026-12-24. An accepted one is still open on GitHub but was merged into `student-benchmark-feedback` by hand.

NetIDs are the ones the pull request or another of these states, with the source in parentheses where it was noted. For the 59 pull requests that were open on 2026-12-15, the kinds of change and the number of tasks come from each one's changed files (`gh pr diff <n> --name-only`, or for a diff GitHub will not serve, over 300 files or 20000 lines, `git diff origin/student-benchmark...<PR head>`, which gives the same list); — means not recorded.

## Pull requests

84 pull requests: 41 accepted, 37 not accepted, and 6 closed whose work landed another way.

| PR | Author | NetIDs | What it holds | Tasks | Outcome |
|---|---|---|---|---|---|
| [#2](https://github.com/RUSH-LAB/nanoagent/pull/2) | zeyuyang8 | — | Release: RUSH Lab, NanoAgent 0.5.0, runs on members' computers, course OpenRouter keys | — | Closed without merging, but the work landed another way: it landed in #3 |
| [#10](https://github.com/RUSH-LAB/nanoagent/pull/10) | sahiljoshi515 | — | run plugins in a RUSH Lab cloud on AWS | — | Not accepted. Code change sent to `devmode`, with no benchmark task. No reason recorded. |
| [#15](https://github.com/RUSH-LAB/nanoagent/pull/15) | JoieMing | — | The release job uploads RUSH Lab again | — | Closed without merging, but the work landed another way: the same fix is commit 0bf1f59f4 |
| [#20](https://github.com/RUSH-LAB/nanoagent/pull/20) | sahiljoshi515 | — | run a member's AI on their own vLLM or SGLang server | — | Not accepted. Code change sent to `devmode`, with no benchmark task. No reason recorded. |
| [#24](https://github.com/RUSH-LAB/nanoagent/pull/24) | hosung-k1m | — | score typed agent submissions automatically | — | Not accepted. Closed by its author on 2026-11-02, minutes after opening. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#25](https://github.com/RUSH-LAB/nanoagent/pull/25) | hosung-k1m | — | plugin agent tasks with no tools | — | Not accepted. Closed by its author on 2026-11-03, within a minute of opening. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#26](https://github.com/RUSH-LAB/nanoagent/pull/26) | hosung-k1m | — | Fix benchmark profiling and single-run scoring | — | Closed without merging, but the work landed another way: it came in through #30, by staff's closing comments |
| [#28](https://github.com/RUSH-LAB/nanoagent/pull/28) | zeyuyang8 | — | Benchmark harnesses on plugin tasks (includes #26) | — | Closed without merging, but the work landed another way: it came in through #30, by staff's closing comments |
| [#29](https://github.com/RUSH-LAB/nanoagent/pull/29) | hosung-k1m | — | Adds any-harness benchmarks on plugin tasks (includes #26 and #28) | — | Closed without merging, but the work landed another way: it came in through #30, by staff's closing comments |
| [#39](https://github.com/RUSH-LAB/nanoagent/pull/39) | aneesha2500 | an127, od20 | stop once the answer is delivered; MinHash filter for repeated tool output | — | Not accepted. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#40](https://github.com/RUSH-LAB/nanoagent/pull/40) | aneesha2500 | an127 | bound a lease renewal by the lease | — | Not accepted. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#41](https://github.com/RUSH-LAB/nanoagent/pull/41) | aneesha2500 | an127 | benchmark a task output with an Enum field | — | Not accepted. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#43](https://github.com/RUSH-LAB/nanoagent/pull/43) | ZhouxiangFang | — | fold large tool results after their first read | — | Not accepted. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#44](https://github.com/RUSH-LAB/nanoagent/pull/44) | XcutingUnicorn235 | rl218 | open and verify plugins on Windows | — | Not accepted. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#45](https://github.com/RUSH-LAB/nanoagent/pull/45) | XcutingUnicorn235 | rl218 | count a request cut off at max_tokens in usage and cost | — | Not accepted. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#46](https://github.com/RUSH-LAB/nanoagent/pull/46) | zhaoshitian | — | prefetch the first tool call; JSON tool results as tables | — | Not accepted. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#47](https://github.com/RUSH-LAB/nanoagent/pull/47) | cccjoshua | — | already-tried memory, a Bloom-filter hook | — | Not accepted. Draft closed by its author on 2026-12-09. Code change sent to `production`, with no benchmark task. No reason recorded. |
| [#48](https://github.com/RUSH-LAB/nanoagent/pull/48) | aneesha2500 | an127 | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#49](https://github.com/RUSH-LAB/nanoagent/pull/49) | as620-rgb | as620, yh207 | cases 006-010 for ten tasks (cases for existing tasks) | 10 | Not accepted. Turned down in review: its contact-deduplicator cases were written for the solver from before staff rebuilt it, and fail against the new one ([review](revise-needed/contact-deduplicator.md)). |
| [#50](https://github.com/RUSH-LAB/nanoagent/pull/50) | as620-rgb | as620, yh207 (PR body) | harnesses pi-sketch and pi-sketch-v2, report, and #49's cases (cases for existing tasks, harness, report) | 10 | Not accepted. Turned down in review: it is stacked on #49 and brings in the same failing contact-deduplicator cases ([review](revise-needed/contact-deduplicator.md)). |
| [#51](https://github.com/RUSH-LAB/nanoagent/pull/51) | swaharoy | sr112 (#55's body) | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#52](https://github.com/RUSH-LAB/nanoagent/pull/52) | omar-dajani | od20 (PR body) | cases for existing tasks | 5 | Accepted |
| [#53](https://github.com/RUSH-LAB/nanoagent/pull/53) | Easy-Bob | zs56 | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#54](https://github.com/RUSH-LAB/nanoagent/pull/54) | Easy-Bob | zs56 | harness, report, other: README.md | 0 | Accepted |
| [#55](https://github.com/RUSH-LAB/nanoagent/pull/55) | tejassaboo | tss10 (PR body) | cases for existing tasks, task fixes | 5 | Accepted |
| [#56](https://github.com/RUSH-LAB/nanoagent/pull/56) | 23saraw | csp8, sw122 (#80's title, same author) | cases for existing tasks, task fixes | 5 | Accepted |
| [#57](https://github.com/RUSH-LAB/nanoagent/pull/57) | aneesha2500 | an127, od20 | harness, report | 0 | Accepted |
| [#58](https://github.com/RUSH-LAB/nanoagent/pull/58) | chloep23 | — | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#59](https://github.com/RUSH-LAB/nanoagent/pull/59) | tejassaboo | sr112, tss10 | NanoAgent harness with a Bloom-filter handbook compressor, and report (harness, report, other: README.md, pyproject.toml, uv.lock) | 0 | Not accepted. Harness and report only, with no task. Staff decided on 2026-12-24 to take only tasks from the pull requests still unmerged. |
| [#60](https://github.com/RUSH-LAB/nanoagent/pull/60) | XcutingUnicorn235 | rl218 | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#61](https://github.com/RUSH-LAB/nanoagent/pull/61) | XcutingUnicorn235 | rl218 | new tasks, cases for existing tasks, task fixes, harness, report | 5 | Accepted |
| [#62](https://github.com/RUSH-LAB/nanoagent/pull/62) | ZiheLiu0424 | — | example of a verified-result history | — | Not accepted. Code change sent to `production`, with no benchmark task. |
| [#63](https://github.com/RUSH-LAB/nanoagent/pull/63) | aidenvierra | ahv5 (PR body) | cases for existing tasks | 5 | Accepted |
| [#64](https://github.com/RUSH-LAB/nanoagent/pull/64) | andrewhamara | ah315, ib38 | new tasks, cases for existing tasks, task fixes | 10 | Accepted |
| [#65](https://github.com/RUSH-LAB/nanoagent/pull/65) | andrewhamara | ah315, ib38 | harness codex-recall and two pi variants, and report (harness, report) | 0 | Not accepted. Harness and report only, with no task. Staff decided on 2026-12-24 to take only tasks from the pull requests still unmerged. |
| [#66](https://github.com/RUSH-LAB/nanoagent/pull/66) | pahchangarg | — | Harness pi toolcache | — | Closed without merging, but the work landed another way: its harness pi-toolcache came in with #103 |
| [#67](https://github.com/RUSH-LAB/nanoagent/pull/67) | jwlieb | jwl10 | new tasks | 5 | Accepted |
| [#68](https://github.com/RUSH-LAB/nanoagent/pull/68) | TheMissingPower | — | ca-overtime-payroll, whs-handicap-index, and cases for three more tasks (new tasks, cases for existing tasks, task fixes) | 5 | Not accepted. Turned down in review: its complementary-or-contrastive cases 006-010 fail against the solver staff rebuilt ([review](revise-needed/complementary-or-contrastive.md)). |
| [#69](https://github.com/RUSH-LAB/nanoagent/pull/69) | aidenvierra | ahv5, jwl10 | harness, report | 0 | Accepted |
| [#70](https://github.com/RUSH-LAB/nanoagent/pull/70) | rachelyin17 | yt52 | concept-trend-shift and other gapmap tasks and cases, ten tasks in all (new tasks, cases for existing tasks) | 10 | Not accepted. Turned down in review: its concept-gap-detection cases 006-010 fail against the solver staff rebuilt on OpenAlex data ([review](revise-needed/concept-gap-detection.md)). |
| [#71](https://github.com/RUSH-LAB/nanoagent/pull/71) | chengostalgic | jc270, ll151 | ten tasks with ten cases each (new tasks, cases for existing tasks, task fixes) | 10 | Not accepted. Turned down in review: it conflicts with staff's rebuild of complementary-or-contrastive, and it contains #68's failing cases ([review](revise-needed/complementary-or-contrastive.md)). |
| [#72](https://github.com/RUSH-LAB/nanoagent/pull/72) | chengostalgic | jc270, ll151 | harness, report | 0 | Accepted |
| [#73](https://github.com/RUSH-LAB/nanoagent/pull/73) | hosung-k1m | hk63 | new tasks, cases for existing tasks | 5 | Accepted |
| [#74](https://github.com/RUSH-LAB/nanoagent/pull/74) | ZiwenLiu2002 | zl166 | `finish_on_verified` and `reuse_plugin_sessions` for plugin chats | — | Not accepted. Code change sent to `production`, with no benchmark task. |
| [#75](https://github.com/RUSH-LAB/nanoagent/pull/75) | howardlinn | cc365, cl330 | cases for existing tasks, task fixes | 10 | Accepted |
| [#76](https://github.com/RUSH-LAB/nanoagent/pull/76) | howardlinn | cc365, cl330 | cases for existing tasks, task fixes, harness, report | 10 | Accepted |
| [#77](https://github.com/RUSH-LAB/nanoagent/pull/77) | tonylexfi | am555 | cases for existing tasks | 5 | Accepted |
| [#78](https://github.com/RUSH-LAB/nanoagent/pull/78) | RixinLiu | rl165, yw251 | new tasks, cases for existing tasks | 10 | Accepted |
| [#79](https://github.com/RUSH-LAB/nanoagent/pull/79) | RixinLiu | rl165, yw251 | harness comp580-agent, and report (harness, report, other: README.md, pyproject.toml, uv.lock) | 0 | Not accepted. Harness and report only, with no task. Staff decided on 2026-12-24 to take only tasks from the pull requests still unmerged. |
| [#80](https://github.com/RUSH-LAB/nanoagent/pull/80) | 23saraw | csp8, sw122 | harness, report | 0 | Accepted |
| [#81](https://github.com/RUSH-LAB/nanoagent/pull/81) | fancasey | cf57, ys121 | harness, report | 0 | Accepted |
| [#82](https://github.com/RUSH-LAB/nanoagent/pull/82) | fancasey | cf57, ys121 | ten exam and automata tasks (new tasks, report, other: .gitignore, install.sh) | 10 | Not accepted. Turned down in review: `install.sh` would run Python outside `benchmark/` to download exam PDFs, so two tasks' starting files are not in the repo ([review](../appendix/stale/feedback/not-merged/exam-digitization.md)). |
| [#83](https://github.com/RUSH-LAB/nanoagent/pull/83) | tonylexfi | am555, fs72 | new tasks, cases for existing tasks, task fixes, harness, report | 10 | Accepted |
| [#84](https://github.com/RUSH-LAB/nanoagent/pull/84) | ishity | yi10, yt52 | harnesses claude-lsh and claude-format, reports, and #70's tasks (new tasks, cases for existing tasks, harness, report) | 10 | Not accepted. Turned down in review: its task changes are exactly #70's, with the same failures ([review](revise-needed/concept-gap-detection.md)). |
| [#85](https://github.com/RUSH-LAB/nanoagent/pull/85) | JamesVescovo24 | jv88 | cases for existing tasks, task fixes | 5 | Accepted |
| [#86](https://github.com/RUSH-LAB/nanoagent/pull/86) | JamesVescovo24 | jv88 | harnesses pi-prompt and pi-briefing, and report (harness, report) | 0 | Not accepted. Harness and report only, with no task. Staff decided on 2026-12-24 to take only tasks from the pull requests still unmerged. |
| [#87](https://github.com/RUSH-LAB/nanoagent/pull/87) | ce52-rice | ce52, hw105 | new tasks, cases for existing tasks | 10 | Accepted |
| [#88](https://github.com/RUSH-LAB/nanoagent/pull/88) | ce52-rice | ce52, hw105 | DSH harness variants for financial questions, and report (harness, report) | 0 | Not accepted. Harness and report only, with no task. Staff decided on 2026-12-24 to take only tasks from the pull requests still unmerged. |
| [#89](https://github.com/RUSH-LAB/nanoagent/pull/89) | gitaher | — | cases for existing tasks | 10 | Accepted |
| [#90](https://github.com/RUSH-LAB/nanoagent/pull/90) | vxanonymous | vtn6 | cases 006-010 for five triage tasks (cases for existing tasks) | 5 | Not accepted. Turned down in review: staff had dropped all five tasks as IT-only on-call work, and it does not address that ([review](../appendix/stale/feedback/unreasonable/triage-root-cause.md)). |
| [#91](https://github.com/RUSH-LAB/nanoagent/pull/91) | tr-c | tc82 | new tasks | 5 | Accepted |
| [#92](https://github.com/RUSH-LAB/nanoagent/pull/92) | vedant-80 | vjb5 | new tasks, cases for existing tasks | 5 | Accepted |
| [#93](https://github.com/RUSH-LAB/nanoagent/pull/93) | vedant-80 | vjb5 | new tasks, cases for existing tasks, harness, report | 5 | Accepted |
| [#94](https://github.com/RUSH-LAB/nanoagent/pull/94) | Dylan1229 | fy27, kw118 | cases 006-010 for ten tasks | — | Not accepted. Closed by its author on 2026-12-15, about two minutes after opening, and never reopened; not reviewed. |
| [#95](https://github.com/RUSH-LAB/nanoagent/pull/95) | Dylan1229 | fy27, kw118 | harness kw118-batch, and report | — | Not accepted. Closed by its author on 2026-12-15, about two minutes after opening, and never reopened; not reviewed. |
| [#96](https://github.com/RUSH-LAB/nanoagent/pull/96) | tr-c | tc82 | harness, report | 0 | Accepted |
| [#97](https://github.com/RUSH-LAB/nanoagent/pull/97) | Federico-Shih | fs72 | new tasks, cases for existing tasks, task fixes, harness, report | 5 | Accepted |
| [#98](https://github.com/RUSH-LAB/nanoagent/pull/98) | raghavbollam | rrb6 | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#99](https://github.com/RUSH-LAB/nanoagent/pull/99) | jackdzi | jd125 | cases for existing tasks | 5 | Accepted |
| [#100](https://github.com/RUSH-LAB/nanoagent/pull/100) | WyattBellinger | wb20 | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#101](https://github.com/RUSH-LAB/nanoagent/pull/101) | lijiahuang1998 | lh111, x1 | harness codex-lean, report, and #89's cases (cases for existing tasks, harness, report) | 10 | Not accepted. Turned down in review: `ruff check` failed on its report script ([review](done/pt-edgar-extractor.md)). Its task cases are already in through #89. |
| [#102](https://github.com/RUSH-LAB/nanoagent/pull/102) | pahchangarg | pp63 | new tasks, cases for existing tasks, task fixes | 5 | Accepted |
| [#103](https://github.com/RUSH-LAB/nanoagent/pull/103) | pahchangarg | pp63, rrb6 | harness, report | 0 | Accepted |
| [#104](https://github.com/RUSH-LAB/nanoagent/pull/104) | WyattBellinger | hk63, jd125, wb20 | harness waveform, and report (harness, report, other: .gitignore, README.md, install.sh) | 0 | Not accepted. Harness and report only, with no task. Staff decided on 2026-12-24 to take only tasks from the pull requests still unmerged. |
| [#105](https://github.com/RUSH-LAB/nanoagent/pull/105) | haotianxia | hx50, sz128 | new tasks, cases for existing tasks, task fixes | 10 | Accepted |
| [#106](https://github.com/RUSH-LAB/nanoagent/pull/106) | haotianxia | hx50, sz128 | harness, report | 0 | Accepted |
| [#107](https://github.com/RUSH-LAB/nanoagent/pull/107) | vxanonymous | vtn6 | harnesses data-query and data-query-v2, report, and #90's cases (cases for existing tasks, harness, report) | 5 | Not accepted. Turned down in review: it is built on #90 and brings in its cases for the five dropped tasks ([review](../appendix/stale/feedback/unreasonable/triage-root-cause.md)). |
| [#108](https://github.com/RUSH-LAB/nanoagent/pull/108) | mt180-01 | mt180 | rumor-traceback, prompt-book, allergy-table, deposit-check, bed-plan (new tasks) | 5 | Not accepted. Turned down in review: its tasks break the README's task rules, with filler data in bed-plan and prompt-book and a deposit-check verifier that contradicts its skill ([review](../appendix/stale/feedback/not-merged/bed-plan.md)). |
| [#109](https://github.com/RUSH-LAB/nanoagent/pull/109) | mt180-01 | mt180 | harness, report | 0 | Accepted |
| [#110](https://github.com/RUSH-LAB/nanoagent/pull/110) | aw153-rice | aw153, zf28 | harness, report | 0 | Accepted |
| [#111](https://github.com/RUSH-LAB/nanoagent/pull/111) | aw153-rice | aw153, zf28 | ten tasks: new ones, and cases for existing ones (new tasks, cases for existing tasks, task fixes) | 10 | Not accepted. Turned down in review: some of its cases use made-up filler, such as a fake reference that names the course, against the README's rule ([review](../appendix/stale/feedback/not-merged/citation-field-mismatch.md)). |
| [#112](https://github.com/RUSH-LAB/nanoagent/pull/112) | pattenmlane | — | cap the reasoning each request replays | — | Not accepted. Code change sent to `production`, with no benchmark task. |
| [#113](https://github.com/RUSH-LAB/nanoagent/pull/113) | MohamadKreidieh | mk232, mt180 | support-refund-desk, adventure-walkthrough, royalty-statement-audit, review-stocking-screen, ci-triage | — | Not accepted. Submitted on 2026-12-18, after the deadline of 2026-12-15 11:59 p.m. CT; not reviewed. |
| [#114](https://github.com/RUSH-LAB/nanoagent/pull/114) | MohamadKreidieh | mk232, mt180 | harness pi-alt, and report | — | Not accepted. Submitted on 2026-12-18, after the deadline of 2026-12-15 11:59 p.m. CT; not reviewed. |

Five more tasks by MohamadKreidieh (unit-inspections, stock-discrepancies, tessaly-upgrade-plan, cancelled-subscriptions, fixture-clashes) are only on the branch `final-tasks-mt180` of their fork, in no pull request.

## Tasks

One row per task and PR, sorted by task, for the 59 pull requests open on 2026-12-15. NEW means `tasks/<task>/` did not exist on `origin/student-benchmark` then. The verdict is the staff review's folder the task is in now, and the outcome says whether the PR's changes to the task were merged, as the task's review records.

| Task | PR | Status | What changes | Staff verdict | Outcome |
|---|---|---|---|---|---|
| access-control-policy-evaluator | #100 | EXISTING | cases 006-010 added | [done](done/access-control-policy-evaluator.md) | merged |
| alaska-aam60-flight-policy | #55 | EXISTING | skill (SKILL.md, policy.txt); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files changed (booking.py, rules.py); removed verifiers/contract.py, verifiers/world.py | [done](done/alaska-aam60-flight-policy.md) | merged |
| allergy-table | #108 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/allergy-table.md) | not merged |
| archive-manifest-builder | #98 | EXISTING | cases 006-010 added; verifier files changed (manifest.py) | [done](done/archive-manifest-builder.md) | merged |
| arena-elo-board | #78 | EXISTING | cases 006-010 added | [done](done/arena-elo-board.md) | merged |
| av-coin-change | #63 | EXISTING | cases 006-010 added | [done](done/av-coin-change.md) | merged |
| av-linear-solver | #63 | EXISTING | cases 006-010 added; verifier files added (sheet.py) | [done](done/av-linear-solver.md) | merged |
| av-maze-path | #63 | EXISTING | cases 006-010 added | [done](done/av-maze-path.md) | merged |
| av-mystery-cipher | #63 | EXISTING | cases 006-010 added | [done](done/av-mystery-cipher.md) | merged |
| av-sudoku-solver | #63 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/av-sudoku-solver.md) | merged |
| baseball-elimination-proof | #99 | EXISTING | cases 006-010 added | [done](done/baseball-elimination-proof.md) | merged |
| bed-plan | #108 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/bed-plan.md) | not merged |
| bill-split | #56 | EXISTING | cases 006-010 added; verifier files added (emailed.py) | [done](done/bill-split.md) | merged |
| binge-watch-planner | #58 | EXISTING | skill (SKILL.md); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files added (calendar_slots.py) | [done](done/binge-watch-planner.md) | merged |
| blackbaud-flight-policy | #55 | EXISTING | skill (SKILL.md, policy.txt); cases 006-010 added; cases 004-005 changed; verifiers 001-005 changed; verifier files changed (booking.py, rules.py); removed verifiers/contract.py, verifiers/scenarios.py, verifiers/world.py | [mergeable](mergeable/blackbaud-flight-policy.md) | merged |
| bloom-memory-auditor | #75 | EXISTING | cases 006-010 added; verifier files changed (audit.py); removed verifiers/memory.py | [unreasonable](../appendix/stale/feedback/unreasonable/bloom-memory-auditor.md) | not merged |
| bloom-memory-auditor | #76 | EXISTING | cases 006-010 added; verifier files changed (audit.py); removed verifiers/memory.py | [unreasonable](../appendix/stale/feedback/unreasonable/bloom-memory-auditor.md) | not merged |
| bpe-tokenize | #78 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/bpe-tokenize.md) | not merged |
| browsing-retry-auditor | #75 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/browsing-retry-auditor.md) | not merged |
| browsing-retry-auditor | #76 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/browsing-retry-auditor.md) | not merged |
| ca-overtime-payroll | #68 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/ca-overtime-payroll.md) | not merged |
| ca-overtime-payroll | #71 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/ca-overtime-payroll.md) | not merged |
| caption-writer | #64 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/caption-writer.md) | not merged |
| cash-flow-bridge-auditor | #87 | EXISTING | cases 006-010 added | [done](done/cash-flow-bridge-auditor.md) | merged |
| catalog-every-source | #83 | EXISTING | cases 006-010 added; verifiers 001-005 changed; verifier files changed (listing.py, sources.py); removed verifiers/catalog.json | [unreasonable](../appendix/stale/feedback/unreasonable/catalog-every-source.md) | merged |
| catalog-every-source | #97 | EXISTING | cases 006-010 added; verifiers 001-005 changed; verifier files changed (listing.py, sources.py); removed verifiers/catalog.json | [unreasonable](../appendix/stale/feedback/unreasonable/catalog-every-source.md) | merged |
| cfg-quiz | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/cfg-quiz.md) | not merged |
| chess-forced-mate | #71 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/chess-forced-mate.md) | not merged |
| chord-chart-transpose | #99 | EXISTING | cases 006-010 added | [done](done/chord-chart-transpose.md) | merged |
| ci-repair | #67 | NEW | new task: skill, cases 001-010, verifiers, env | [technical](../appendix/stale/feedback/technical/ci-repair.md) | merged |
| cinema-seat-map | #64 | NEW | new task: skill, cases 001-010, verifiers, env | [done](done/cinema-seat-map.md) | merged |
| cipher-crack | #78 | EXISTING | cases 006-010 added | [duplicates](../appendix/stale/feedback/duplicates/cipher-crack.md) | not merged |
| citation-field-mismatch | #111 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/citation-field-mismatch.md) | not merged |
| citations-not-on-pubmed | #111 | EXISTING | cases 006-010 added | [done](done/citations-not-on-pubmed.md) | not merged |
| college-savings | #92 | EXISTING | cases 006-010 added | [done](done/college-savings.md) | merged |
| college-savings | #93 | EXISTING | cases 006-010 added | [done](done/college-savings.md) | merged |
| complementary-or-contrastive | #68 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/complementary-or-contrastive.md) | not merged |
| complementary-or-contrastive | #71 | EXISTING | cases 006-010 added; verifiers 002-003, 005 changed; verifier files changed (phonology.py) | [revise-needed](revise-needed/complementary-or-contrastive.md) | not merged |
| concept-cooccurrence-query | #70 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/concept-cooccurrence-query.md) | not merged |
| concept-cooccurrence-query | #84 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/concept-cooccurrence-query.md) | not merged |
| concept-gap-detection | #70 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/concept-gap-detection.md) | not merged |
| concept-gap-detection | #84 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/concept-gap-detection.md) | not merged |
| concept-trend-shift | #70 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/concept-trend-shift.md) | not merged |
| concept-trend-shift | #84 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/concept-trend-shift.md) | not merged |
| contact-deduplicator | #49 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/contact-deduplicator.md) | not merged |
| contact-deduplicator | #50 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/contact-deduplicator.md) | not merged |
| context-trimmer | #58 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/context-trimmer.md) | not merged |
| course-schedule-builder | #75 | EXISTING | cases 006-010 added | [done](done/course-schedule-builder.md) | merged |
| course-schedule-builder | #76 | EXISTING | cases 006-010 added | [done](done/course-schedule-builder.md) | merged |
| crossword-grid-numbering | #99 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/crossword-grid-numbering.md) | not merged |
| currency-exchange | #111 | EXISTING | cases 006-010 added; verifier files changed (ecb.py) | [done](done/currency-exchange.md) | not merged |
| daily-distinct-counter | #98 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/daily-distinct-counter.md) | merged |
| database-crash-recovery | #71 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/database-crash-recovery.md) | not merged |
| dead-end-escape-route | #75 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/dead-end-escape-route.md) | not merged |
| dead-end-escape-route | #76 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/dead-end-escape-route.md) | not merged |
| deadlock-doctor | #71 | EXISTING | cases 006-010 added; verifier files changed (snapshot.py) | [unreasonable](../appendix/stale/feedback/unreasonable/deadlock-doctor.md) | not merged |
| debt-maturity-schedule | #87 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/debt-maturity-schedule.md) | merged |
| debt-payoff-plan | #92 | NEW | new task: skill, cases 001-010, verifiers, env | [done](done/debt-payoff-plan.md) | merged |
| debt-payoff-plan | #93 | NEW | new task: skill, cases 001-010, verifiers, env | [done](done/debt-payoff-plan.md) | merged |
| degree-audit-checker | #99 | EXISTING | cases 006-010 added | [done](done/degree-audit-checker.md) | merged |
| dependency-order-analyzer | #100 | EXISTING | skill (SKILL.md); cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/dependency-order-analyzer.md) | not merged |
| dependency-ordering | #85 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (workflows.py) | [unreasonable](../appendix/stale/feedback/unreasonable/dependency-ordering.md) | not merged |
| deposit-check | #108 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/deposit-check.md) | not merged |
| dfa-quiz | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/dfa-quiz.md) | not merged |
| dinner-plan-verifier | #73 | EXISTING | cases 006-010 added | [done](done/dinner-plan-verifier.md) | merged |
| dns-zone-resolution-simulator | #98 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/dns-zone-resolution-simulator.md) | not merged |
| dormant-source-report | #83 | NEW | new task: skill with tools, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/dormant-source-report.md) | merged |
| dormant-source-report | #97 | NEW | new task: skill with tools, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/dormant-source-report.md) | merged |
| energy-corporate-flight-booking | #51 | EXISTING | skill (SKILL.md, policy.txt); cases 006-010 added; cases 001, 003-004 changed; verifiers 001-005 changed; verifier files changed (booking.py, rules.py); removed verifiers/contract.py | [mergeable](mergeable/energy-corporate-flight-booking.md) | merged |
| eps-dilution-review | #87 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/eps-dilution-review.md) | merged |
| event-order-planner | #111 | EXISTING | cases 006-010 added | [done](done/event-order-planner.md) | not merged |
| exam-digitization | #82 | NEW | new task: skill with tools, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/exam-digitization.md) | not merged |
| expense-settler | #53 | EXISTING | cases 006-010 added | [done](done/expense-settler.md) | merged |
| file-permission-check | #71 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/file-permission-check.md) | not merged |
| financial-covenant-screener | #87 | EXISTING | cases 006-010 added | [done](done/financial-covenant-screener.md) | merged |
| financial-filing-fact-retriever | #87 | EXISTING | cases 006-010 added | [done](done/financial-filing-fact-retriever.md) | merged |
| financial-ratio-evidence-builder | #87 | EXISTING | cases 006-010 added | [mergeable](mergeable/financial-ratio-evidence-builder.md) | merged |
| flight-router | #111 | EXISTING | cases 006-010 added | [done](done/flight-router.md) | not merged |
| flight-watch-alerts | #75 | EXISTING | cases 006-010 added | [done](done/flight-watch-alerts.md) | merged |
| flight-watch-alerts | #76 | EXISTING | cases 006-010 added | [done](done/flight-watch-alerts.md) | merged |
| gap-backtest | #70 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/gap-backtest.md) | not merged |
| gap-backtest | #84 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/gap-backtest.md) | not merged |
| gapmap-benchmark-report | #70 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/gapmap-benchmark-report.md) | not merged |
| gapmap-benchmark-report | #84 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/gapmap-benchmark-report.md) | not merged |
| gapmap-concept-clusters | #70 | EXISTING | cases 006-010 added | [mergeable](mergeable/gapmap-concept-clusters.md) | not merged |
| gapmap-concept-clusters | #84 | EXISTING | cases 006-010 added | [mergeable](mergeable/gapmap-concept-clusters.md) | not merged |
| gapmap-concept-normalize | #70 | EXISTING | cases 006-010 added | [technical](../appendix/stale/feedback/technical/gapmap-concept-normalize.md) | not merged |
| gapmap-concept-normalize | #84 | EXISTING | cases 006-010 added | [technical](../appendix/stale/feedback/technical/gapmap-concept-normalize.md) | not merged |
| gapmap-rater-agreement | #70 | EXISTING | cases 006-010 added | [mergeable](mergeable/gapmap-rater-agreement.md) | not merged |
| gapmap-rater-agreement | #84 | EXISTING | cases 006-010 added | [mergeable](mergeable/gapmap-rater-agreement.md) | not merged |
| gapmap-venn-regions | #70 | EXISTING | cases 006-010 added | [mergeable](mergeable/gapmap-venn-regions.md) | not merged |
| gapmap-venn-regions | #84 | EXISTING | cases 006-010 added | [mergeable](mergeable/gapmap-venn-regions.md) | not merged |
| grade-calculator | #58 | EXISTING | cases 006-010 added | [done](done/grade-calculator.md) | merged |
| grocery-basket-optimizer | #100 | EXISTING | cases 006-010 added | [done](done/grocery-basket-optimizer.md) | merged |
| harness-run-comparison | #48 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/harness-run-comparison.md) | merged |
| hidden-unicode-scan | #78 | EXISTING | cases 006-010 added | [done](done/hidden-unicode-scan.md) | merged |
| holiday-deadline | #53 | EXISTING | cases 006-010 added; verifier files changed (holidays.json) | [done](done/holiday-deadline.md) | merged |
| houston-crash-qa | #75 | EXISTING | cases 006-010 added; verifier files changed (contract.py, crashes.py) | [revise-needed](revise-needed/houston-crash-qa.md) | merged |
| houston-crash-qa | #76 | EXISTING | cases 006-010 added; verifier files changed (contract.py, crashes.py) | [revise-needed](revise-needed/houston-crash-qa.md) | merged |
| identifier-validator | #49 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/identifier-validator.md) | not merged |
| identifier-validator | #50 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/identifier-validator.md) | not merged |
| invoice-reconciliation | #85 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (ledger.py) | [done](done/invoice-reconciliation.md) | merged |
| ipa-flight-policy | #55 | EXISTING | skill (SKILL.md, policy.txt); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files changed (booking.py, rules.py); removed verifiers/contract.py, verifiers/world.py | [mergeable](mergeable/ipa-flight-policy.md) | merged |
| json-schema-migration | #85 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (migrate.py) | [unreasonable](../appendix/stale/feedback/unreasonable/json-schema-migration.md) | merged |
| kv-cache-planner | #78 | EXISTING | cases 006-010 added | [technical](../appendix/stale/feedback/technical/kv-cache-planner.md) | merged |
| lease-liability-reconciliation | #87 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/lease-liability-reconciliation.md) | merged |
| library-fines | #58 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/library-fines.md) | merged |
| library-shelf-reading-audit | #100 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/library-shelf-reading-audit.md) | merged |
| lineage-license-check | #83 | NEW | new task: skill, cases 001-010, verifiers, env | [technical](../appendix/stale/feedback/technical/lineage-license-check.md) | merged |
| lineage-license-check | #97 | NEW | new task: skill, cases 001-010, verifiers, env | [technical](../appendix/stale/feedback/technical/lineage-license-check.md) | merged |
| listening-recap | #60 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/listening-recap.md) | merged |
| listening-recap | #61 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/listening-recap.md) | merged (the same change as #60's; its review names only #60) |
| llm-trace-auditor | #48 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (runs.py) | [unreasonable](../appendix/stale/feedback/unreasonable/llm-trace-auditor.md) | merged |
| log-failure-detection | #85 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (jobs.py) | [unreasonable](../appendix/stale/feedback/unreasonable/log-failure-detection.md) | merged |
| lsh-ast-canonicalizer | #52 | EXISTING | cases 006-010 added | [technical](../appendix/stale/feedback/technical/lsh-ast-canonicalizer.md) | merged |
| lsh-ast-shingler | #52 | EXISTING | cases 006-010 added | [mergeable](mergeable/lsh-ast-shingler.md) | merged |
| lsh-band-matcher | #52 | EXISTING | cases 006-010 added | [mergeable](mergeable/lsh-band-matcher.md) | merged |
| lsh-markdown-auditor | #52 | EXISTING | cases 006-010 added | [mergeable](mergeable/lsh-markdown-auditor.md) | merged |
| lsh-minhash-signer | #52 | EXISTING | cases 006-010 added | [mergeable](mergeable/lsh-minhash-signer.md) | merged |
| marketing-flight-booking | #51 | NEW | new task: skill, cases 001-010, verifiers, env | [mergeable](mergeable/marketing-flight-booking.md) | merged |
| mbpp-concept-tagger | #48 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/mbpp-concept-tagger.md) | merged |
| meal-plan-grocery | #56 | EXISTING | cases 006-010 added; verifier files changed (groceries.py) | [revise-needed](revise-needed/meal-plan-grocery.md) | merged |
| meeting-scheduler | #60 | EXISTING | cases 006-010 added; verifiers 001-005 changed; verifier files changed (rules.py, schedule.py) | [done](done/meeting-scheduler.md) | merged |
| meeting-scheduler | #61 | EXISTING | cases 006-010 added; verifiers 001-005 changed; verifier files changed (rules.py, schedule.py) | [done](done/meeting-scheduler.md) | merged (the same change as #60's; its review names only #60) |
| meeting-slot-finder | #102 | EXISTING | cases 006-010 added | [done](done/meeting-slot-finder.md) | merged |
| memory-pressure-planner | #102 | EXISTING | skill (SKILL.md); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files changed (apps.py) | [unreasonable](../appendix/stale/feedback/unreasonable/memory-pressure-planner.md) | merged |
| metro-route-planner | #75 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/metro-route-planner.md) | merged |
| metro-route-planner | #76 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/metro-route-planner.md) | merged |
| minesweeper-verifier | #73 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/minesweeper-verifier.md) | merged |
| mnist-math | #64 | EXISTING | cases 006-010 added | [done](done/mnist-math.md) | merged |
| model-swap-audit | #78 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/model-swap-audit.md) | merged |
| mortgage-payoff | #92 | EXISTING | cases 006-010 added | [done](done/mortgage-payoff.md) | merged |
| mortgage-payoff | #93 | EXISTING | cases 006-010 added | [done](done/mortgage-payoff.md) | merged |
| navigation-trap-mapper | #75 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (navmap.py) | [unreasonable](../appendix/stale/feedback/unreasonable/navigation-trap-mapper.md) | merged |
| navigation-trap-mapper | #76 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (navmap.py) | [unreasonable](../appendix/stale/feedback/unreasonable/navigation-trap-mapper.md) | merged |
| nebraska-flight-policy | #55 | EXISTING | skill (SKILL.md, policy.txt); cases 006-010 added; cases 002, 004-005 changed; verifiers 001-005 changed; verifier files changed (booking.py, rules.py); removed verifiers/contract.py, verifiers/world.py | [mergeable](mergeable/nebraska-flight-policy.md) | merged |
| netcode-delay-replay | #102 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/netcode-delay-replay.md) | merged |
| noisy-mcq-grading | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/noisy-mcq-grading.md) | not merged |
| order-migration | #67 | NEW | new task: skill with tools, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/order-migration.md) | merged |
| order-record-repair | #75 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/order-record-repair.md) | merged |
| order-record-repair | #76 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/order-record-repair.md) | merged |
| oscar-film-finder | #111 | EXISTING | cases 006-010 added; verifier files changed (data.py) | [revise-needed](revise-needed/oscar-film-finder.md) | not merged |
| parcel-postage | #111 | EXISTING | cases 006-010 added; verifiers 001, 003, 005 changed; verifier files changed (postage.py) | [revise-needed](revise-needed/parcel-postage.md) | not merged |
| path-probe | #78 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/path-probe.md) | merged |
| pharma-distributor-flight-booking-v1 | #51 | NEW | new task: skill, cases 001-010, verifiers, env | [mergeable](mergeable/pharma-distributor-flight-booking-v1.md) | merged |
| photo-editor | #64 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/photo-editor.md) | merged |
| pogo-calculate-verifier | #73 | EXISTING | cases 006-010 added | [done](done/pogo-calculate-verifier.md) | merged |
| poisoned-listing | #83 | EXISTING | cases 006-010 added; verifier files changed (catalog.py) | [unreasonable](../appendix/stale/feedback/unreasonable/poisoned-listing.md) | merged |
| poisoned-listing | #97 | EXISTING | cases 006-010 added; verifier files changed (catalog.py) | [unreasonable](../appendix/stale/feedback/unreasonable/poisoned-listing.md) | merged |
| prereq-semester-planner | #102 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/prereq-semester-planner.md) | merged |
| prompt-book | #108 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/prompt-book.md) | not merged |
| prompt-context-packer | #48 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/prompt-context-packer.md) | merged |
| pt-constraint-check | #89 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/pt-constraint-check.md) | merged |
| pt-constraint-check | #101 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/pt-constraint-check.md) | not merged |
| pt-edgar-extractor | #89 | EXISTING | cases 006-010 added | [done](done/pt-edgar-extractor.md) | merged |
| pt-edgar-extractor | #101 | EXISTING | cases 006-010 added | [done](done/pt-edgar-extractor.md) | not merged |
| pt-feedback-memory | #89 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-feedback-memory.md) | merged |
| pt-feedback-memory | #101 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-feedback-memory.md) | not merged |
| pt-news-asof | #89 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-news-asof.md) | merged |
| pt-news-asof | #101 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-news-asof.md) | not merged |
| pt-policy-revision | #89 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-policy-revision.md) | merged |
| pt-policy-revision | #101 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-policy-revision.md) | not merged |
| pt-portfolio-metrics | #89 | EXISTING | cases 006-010 added | [done](done/pt-portfolio-metrics.md) | merged |
| pt-portfolio-metrics | #101 | EXISTING | cases 006-010 added | [done](done/pt-portfolio-metrics.md) | not merged |
| pt-profile-allocation | #89 | EXISTING | cases 006-010 added | [done](done/pt-profile-allocation.md) | merged |
| pt-profile-allocation | #101 | EXISTING | cases 006-010 added | [done](done/pt-profile-allocation.md) | not merged |
| pt-purged-walkforward | #89 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-purged-walkforward.md) | merged |
| pt-purged-walkforward | #101 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-purged-walkforward.md) | not merged |
| pt-technical-signals | #89 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/pt-technical-signals.md) | merged |
| pt-technical-signals | #101 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/pt-technical-signals.md) | not merged |
| pt-trade-replay | #89 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-trade-replay.md) | merged |
| pt-trade-replay | #101 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/pt-trade-replay.md) | not merged |
| pubmed-coauthor-paper-count | #111 | EXISTING | cases 006-010 added | [mergeable](mergeable/pubmed-coauthor-paper-count.md) | not merged |
| pubmed-full-text-available | #111 | EXISTING | cases 006-010 added; verifier files changed (pubmed.py) | [mergeable](mergeable/pubmed-full-text-available.md) | not merged |
| pumping-quiz | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/pumping-quiz.md) | not merged |
| puzzle-solver | #64 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/puzzle-solver.md) | merged |
| quake-finder | #53 | EXISTING | cases 006-010 added | [done](done/quake-finder.md) | merged |
| receipt-top-item | #64 | EXISTING | cases 006-010 added; verifier files changed (receipts.py) | [unreasonable](../appendix/stale/feedback/unreasonable/receipt-top-item.md) | merged |
| refill-too-soon | #111 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/refill-too-soon.md) | not merged |
| regents-algebra-grading | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/regents-algebra-grading.md) | not merged |
| regents-ela-grading | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/regents-ela-grading.md) | not merged |
| regex-from-examples | #53 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/regex-from-examples.md) | merged |
| regex-quiz | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/regex-quiz.md) | not merged |
| restatement-aware-growth-calculator | #87 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/restatement-aware-growth-calculator.md) | merged |
| retirement-planner | #92 | EXISTING | cases 006-010 added | [done](done/retirement-planner.md) | merged |
| retirement-planner | #93 | EXISTING | cases 006-010 added | [done](done/retirement-planner.md) | merged |
| retrieval-metrics-auditor | #48 | EXISTING | cases 006-010 added | [mergeable](mergeable/retrieval-metrics-auditor.md) | merged |
| revenue-consolidation-review | #87 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/revenue-consolidation-review.md) | merged |
| rrule-expander | #49 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/rrule-expander.md) | not merged |
| rrule-expander | #50 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/rrule-expander.md) | not merged |
| rsu-next-vest | #73 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/rsu-next-vest.md) | merged |
| rumor-traceback | #108 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/rumor-traceback.md) | not merged |
| run-splits | #60 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/run-splits.md) | merged |
| run-splits | #61 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/run-splits.md) | merged (the same change as #60's; its review names only #60) |
| schedule-change-reconciler | #100 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/schedule-change-reconciler.md) | merged |
| schema-call-check | #56 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/schema-call-check.md) | merged |
| schema-mapper | #60 | EXISTING | cases 006-010 added; verifiers 001-005 changed; verifier files added (columns.py); verifier files changed (mapping.py, vocab.py); removed verifiers/generator.py | [technical](../appendix/stale/feedback/technical/schema-mapper.md) | merged |
| schema-mapper | #61 | EXISTING | cases 006-010 added; verifiers 001-005 changed; verifier files added (columns.py); verifier files changed (mapping.py, vocab.py); removed verifiers/generator.py | [technical](../appendix/stale/feedback/technical/schema-mapper.md) | merged (the same change as #60's; its review names only #60) |
| secret-santa-matcher | #99 | EXISTING | cases 006-010 added | [done](done/secret-santa-matcher.md) | merged |
| semantic-open-grading | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/semantic-open-grading.md) | not merged |
| shape-scene-qa | #64 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/shape-scene-qa.md) | merged |
| shipment-export-audit | #67 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/shipment-export-audit.md) | merged |
| shipping-company-flight-booking | #51 | EXISTING | skill (SKILL.md, policy.txt); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files changed (booking.py, rules.py); removed verifiers/contract.py | [mergeable](mergeable/shipping-company-flight-booking.md) | merged |
| shortest-path-grid | #68 | EXISTING | cases 006-010 added; cases 001-005 changed | [unreasonable](../appendix/stale/feedback/unreasonable/shortest-path-grid.md) | not merged |
| shortest-path-grid | #71 | EXISTING | cases 006-010 added; cases 001-005 changed; verifier files changed (grid.py) | [unreasonable](../appendix/stale/feedback/unreasonable/shortest-path-grid.md) | not merged |
| simhash-state-dedup | #75 | EXISTING | skill (SKILL.md); cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/simhash-state-dedup.md) | merged |
| simhash-state-dedup | #76 | EXISTING | skill (SKILL.md); cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/simhash-state-dedup.md) | merged |
| spec-from-openapi | #83 | EXISTING | skill (SKILL.md, tools); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files added (fixtures/brightdesk.json, fixtures/ledgerline.json, fixtures/mintleaf.json, fixtures/orbitcast.json, fixtures/seal.py, fixtures/tidewater-freight.json); verifier files changed (connector.py, fixtures/aqua-metrics.json); removed verifiers/api.py, verifiers/contract.py, verifiers/engine.py, verifiers/fixtures/records.json | [unreasonable](../appendix/stale/feedback/unreasonable/spec-from-openapi.md) | merged |
| spec-from-openapi | #97 | EXISTING | skill (SKILL.md, tools); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files added (fixtures/brightdesk.json, fixtures/ledgerline.json, fixtures/mintleaf.json, fixtures/orbitcast.json, fixtures/seal.py, fixtures/tidewater-freight.json); verifier files changed (connector.py, fixtures/aqua-metrics.json); removed verifiers/api.py, verifiers/contract.py, verifiers/engine.py, verifiers/fixtures/records.json | [unreasonable](../appendix/stale/feedback/unreasonable/spec-from-openapi.md) | merged |
| sportsbrief-budget | #105 | EXISTING | cases 006-010 added | [done](done/sportsbrief-budget.md) | merged |
| sportsbrief-dedup | #105 | EXISTING | cases 006-010 added | [mergeable](mergeable/sportsbrief-dedup.md) | merged |
| sportsbrief-factcheck | #105 | EXISTING | cases 006-010 added | [mergeable](mergeable/sportsbrief-factcheck.md) | merged |
| sportsbrief-schedule | #105 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/sportsbrief-schedule.md) | merged |
| sportsbrief-standings | #105 | EXISTING | cases 006-010 added | [mergeable](mergeable/sportsbrief-standings.md) | merged |
| sql-query-repair | #85 | EXISTING | skill (SKILL.md); cases 006-010 added; verifiers 001-005 changed; verifier files added (reports.py); verifier files changed (repair.py) | [unreasonable](../appendix/stale/feedback/unreasonable/sql-query-repair.md) | merged |
| sqlite-query-writer | #49 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/sqlite-query-writer.md) | not merged |
| sqlite-query-writer | #50 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/sqlite-query-writer.md) | not merged |
| supplier-invoice-match | #67 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/supplier-invoice-match.md) | merged |
| svg-chart-qa | #64 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/svg-chart-qa.md) | merged |
| sz-dependency-timeline | #105 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (operation.py, timeline.py) | [mergeable](mergeable/sz-dependency-timeline.md) | merged |
| sz-event-session-groups | #105 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/sz-event-session-groups.md) | merged |
| sz-fefo-allocation | #105 | EXISTING | cases 006-010 added; cases 001-005 changed | [done](done/sz-fefo-allocation.md) | merged |
| sz-free-slot-grid | #105 | EXISTING | skill (SKILL.md); cases 006-010 added; verifier files changed (slots.py) | [mergeable](mergeable/sz-free-slot-grid.md) | merged |
| sz-reference-reconcile | #105 | EXISTING | cases 006-010 added | [mergeable](mergeable/sz-reference-reconcile.md) | merged |
| tamucc-flight-policy | #55 | EXISTING | skill (SKILL.md, policy.txt); cases 006-010 added; cases 001-005 changed; verifiers 001-005 changed; verifier files changed (booking.py, rules.py); removed verifiers/contract.py, verifiers/world.py | [mergeable](mergeable/tamucc-flight-policy.md) | merged |
| tax-bridge-review | #87 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/tax-bridge-review.md) | merged |
| tax-refund-estimate | #92 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/tax-refund-estimate.md) | merged |
| tax-refund-estimate | #93 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/tax-refund-estimate.md) | merged |
| tc82-cms-error-auditor | #91 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/tc82-cms-error-auditor.md) | merged |
| tc82-dialect-corpus-filter | #91 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/tc82-dialect-corpus-filter.md) | merged |
| tc82-habitual-be-tabulator | #91 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/tc82-habitual-be-tabulator.md) | merged |
| tc82-text-stream-cleaner | #91 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/tc82-text-stream-cleaner.md) | merged |
| tc82-transcript-normalizer | #91 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/tc82-transcript-normalizer.md) | merged |
| telecommunications-flight-booking-v1 | #51 | NEW | new task: skill, cases 001-010, verifiers, env | [mergeable](mergeable/telecommunications-flight-booking-v1.md) | merged |
| tetris-verifier | #73 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/tetris-verifier.md) | merged |
| tfidf-keyword-extract | #70 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/tfidf-keyword-extract.md) | not merged |
| tfidf-keyword-extract | #84 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/tfidf-keyword-extract.md) | not merged |
| thrift-markdown | #58 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/thrift-markdown.md) | merged |
| tic-tac-toe-best-move | #64 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/tic-tac-toe-best-move.md) | merged |
| ticket-recovery | #67 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/ticket-recovery.md) | merged |
| timeclock-overtime-pay | #102 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/timeclock-overtime-pay.md) | merged |
| timesheet-invoice | #60 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/timesheet-invoice.md) | merged |
| timesheet-invoice | #61 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/timesheet-invoice.md) | merged (the same change as #60's; its review names only #60) |
| tm-quiz | #82 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/tm-quiz.md) | not merged |
| tonylexfi-budget-portfolio | #77 | EXISTING | cases 006-010 added | [done](done/tonylexfi-budget-portfolio.md) | merged |
| tonylexfi-budget-portfolio | #83 | EXISTING | cases 006-010 added | [done](done/tonylexfi-budget-portfolio.md) | merged |
| tonylexfi-drift-plan | #77 | EXISTING | cases 006-010 added | [mergeable](mergeable/tonylexfi-drift-plan.md) | merged |
| tonylexfi-drift-plan | #83 | EXISTING | cases 006-010 added | [mergeable](mergeable/tonylexfi-drift-plan.md) | merged |
| tonylexfi-evidence-audit | #77 | EXISTING | cases 006-010 added | [mergeable](mergeable/tonylexfi-evidence-audit.md) | merged |
| tonylexfi-evidence-audit | #83 | EXISTING | cases 006-010 added | [mergeable](mergeable/tonylexfi-evidence-audit.md) | merged |
| tonylexfi-facility-link | #77 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/tonylexfi-facility-link.md) | merged |
| tonylexfi-facility-link | #83 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/tonylexfi-facility-link.md) | merged |
| tonylexfi-vintage-guard | #77 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/tonylexfi-vintage-guard.md) | merged |
| tonylexfi-vintage-guard | #83 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/tonylexfi-vintage-guard.md) | merged |
| tool-index | #56 | EXISTING | cases 006-010 added; verifier files changed (index.py) | [unreasonable](../appendix/stale/feedback/unreasonable/tool-index.md) | merged |
| trace-router-packet | #71 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/trace-router-packet.md) | not merged |
| traffic-light-schedule-evaluator | #98 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/traffic-light-schedule-evaluator.md) | merged |
| transit-fare-check | #53 | NEW | new task: skill, cases 001-010, verifiers, env | [revise-needed](revise-needed/transit-fare-check.md) | merged |
| triage-blast-radius | #90 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-blast-radius.md) | not merged |
| triage-blast-radius | #107 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-blast-radius.md) | not merged |
| triage-heavy-hitters | #90 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-heavy-hitters.md) | not merged |
| triage-heavy-hitters | #107 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-heavy-hitters.md) | not merged |
| triage-log-templates | #90 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-log-templates.md) | not merged |
| triage-log-templates | #107 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-log-templates.md) | not merged |
| triage-root-cause | #90 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-root-cause.md) | not merged |
| triage-root-cause | #107 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-root-cause.md) | not merged |
| triage-similar-incidents | #90 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-similar-incidents.md) | not merged |
| triage-similar-incidents | #107 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/triage-similar-incidents.md) | not merged |
| tsp-map | #64 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/tsp-map.md) | merged |
| vc-data-normalizer | #49 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-data-normalizer.md) | not merged |
| vc-data-normalizer | #50 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-data-normalizer.md) | not merged |
| vc-graph-builder | #49 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-graph-builder.md) | not merged |
| vc-graph-builder | #50 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-graph-builder.md) | not merged |
| vc-query-evaluator | #49 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-query-evaluator.md) | not merged |
| vc-query-evaluator | #50 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-query-evaluator.md) | not merged |
| vc-report-generator | #49 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/vc-report-generator.md) | not merged |
| vc-report-generator | #50 | EXISTING | cases 006-010 added | [revise-needed](revise-needed/vc-report-generator.md) | not merged |
| vc-yc-extractor | #49 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-yc-extractor.md) | not merged |
| vc-yc-extractor | #50 | EXISTING | cases 006-010 added | [mergeable](mergeable/vc-yc-extractor.md) | not merged |
| web-log-parser | #49 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/web-log-parser.md) | not merged |
| web-log-parser | #50 | EXISTING | cases 006-010 added | [unreasonable](../appendix/stale/feedback/unreasonable/web-log-parser.md) | not merged |
| whs-handicap-index | #68 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/whs-handicap-index.md) | not merged |
| whs-handicap-index | #71 | NEW | new task: skill, cases 001-010, verifiers, env | [not-merged](../appendix/stale/feedback/not-merged/whs-handicap-index.md) | not merged |
| word-guess | #56 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/word-guess.md) | merged |
| word-ladder | #68 | EXISTING | skill (SKILL.md); cases 006-010 added; cases 001, 003, 005 changed; verifier files changed (ladder.py); removed verifiers/words.py | [visual-game](../appendix/stale/feedback/visual-game/word-ladder.md) | not merged |
| word-ladder | #71 | EXISTING | skill (SKILL.md); cases 006-010 added; cases 001, 003, 005 changed; verifiers 002-003 changed; verifier files changed (ladder.py); removed verifiers/words.py | [visual-game](../appendix/stale/feedback/visual-game/word-ladder.md) | not merged |
| word-search-coordinate-solver | #98 | EXISTING | cases 006-010 added | [visual-game](../appendix/stale/feedback/visual-game/word-search-coordinate-solver.md) | merged |
| yw251-cron-window-audit | #78 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/yw251-cron-window-audit.md) | merged |
| yw251-rate-limit-replay | #78 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/yw251-rate-limit-replay.md) | merged |
| yw251-sla-credit-audit | #78 | NEW | new task: skill, cases 001-010, verifiers, env | [unreasonable](../appendix/stale/feedback/unreasonable/yw251-sla-credit-audit.md) | merged |

## Tasks touched by more than one PR

The overlaps among the pull requests open on 2026-12-15, each decided since.

- bloom-memory-auditor: #75, #76 (the same change in each): neither merged
- browsing-retry-auditor: #75, #76 (the same change in each): neither merged
- ca-overtime-payroll: #68, #71 (the same change in each): neither merged
- catalog-every-source: #83, #97 (the same change in each): both merged
- college-savings: #92, #93 (the same change in each): both merged
- complementary-or-contrastive: #68, #71 (different changes): neither merged
- concept-cooccurrence-query: #70, #84 (the same change in each): neither merged
- concept-gap-detection: #70, #84 (the same change in each): neither merged
- concept-trend-shift: #70, #84 (the same change in each): neither merged
- contact-deduplicator: #49, #50 (the same change in each): neither merged
- course-schedule-builder: #75, #76 (the same change in each): both merged
- dead-end-escape-route: #75, #76 (the same change in each): neither merged
- debt-payoff-plan: #92, #93 (the same change in each): both merged
- dormant-source-report: #83, #97 (the same change in each): both merged
- flight-watch-alerts: #75, #76 (the same change in each): both merged
- gap-backtest: #70, #84 (the same change in each): neither merged
- gapmap-benchmark-report: #70, #84 (the same change in each): neither merged
- gapmap-concept-clusters: #70, #84 (the same change in each): neither merged
- gapmap-concept-normalize: #70, #84 (the same change in each): neither merged
- gapmap-rater-agreement: #70, #84 (the same change in each): neither merged
- gapmap-venn-regions: #70, #84 (the same change in each): neither merged
- houston-crash-qa: #75, #76 (the same change in each): both merged
- identifier-validator: #49, #50 (the same change in each): neither merged
- lineage-license-check: #83, #97 (the same change in each): both merged
- listening-recap: #60, #61 (the same change in each): both merged
- meeting-scheduler: #60, #61 (the same change in each): both merged
- metro-route-planner: #75, #76 (the same change in each): both merged
- mortgage-payoff: #92, #93 (the same change in each): both merged
- navigation-trap-mapper: #75, #76 (the same change in each): both merged
- order-record-repair: #75, #76 (the same change in each): both merged
- poisoned-listing: #83, #97 (the same change in each): both merged
- pt-constraint-check: #89, #101 (the same change in each): #89 merged, #101 not
- pt-edgar-extractor: #89, #101 (the same change in each): #89 merged, #101 not
- pt-feedback-memory: #89, #101 (the same change in each): #89 merged, #101 not
- pt-news-asof: #89, #101 (the same change in each): #89 merged, #101 not
- pt-policy-revision: #89, #101 (the same change in each): #89 merged, #101 not
- pt-portfolio-metrics: #89, #101 (the same change in each): #89 merged, #101 not
- pt-profile-allocation: #89, #101 (the same change in each): #89 merged, #101 not
- pt-purged-walkforward: #89, #101 (the same change in each): #89 merged, #101 not
- pt-technical-signals: #89, #101 (the same change in each): #89 merged, #101 not
- pt-trade-replay: #89, #101 (the same change in each): #89 merged, #101 not
- retirement-planner: #92, #93 (the same change in each): both merged
- rrule-expander: #49, #50 (the same change in each): neither merged
- run-splits: #60, #61 (the same change in each): both merged
- schema-mapper: #60, #61 (the same change in each): both merged
- shortest-path-grid: #68, #71 (different changes): neither merged
- simhash-state-dedup: #75, #76 (the same change in each): both merged
- spec-from-openapi: #83, #97 (the same change in each): both merged
- sqlite-query-writer: #49, #50 (the same change in each): neither merged
- tax-refund-estimate: #92, #93 (the same change in each): both merged
- tfidf-keyword-extract: #70, #84 (the same change in each): neither merged
- timesheet-invoice: #60, #61 (the same change in each): both merged
- tonylexfi-budget-portfolio: #77, #83 (the same change in each): both merged
- tonylexfi-drift-plan: #77, #83 (the same change in each): both merged
- tonylexfi-evidence-audit: #77, #83 (the same change in each): both merged
- tonylexfi-facility-link: #77, #83 (the same change in each): both merged
- tonylexfi-vintage-guard: #77, #83 (the same change in each): both merged
- triage-blast-radius: #90, #107 (the same change in each): neither merged
- triage-heavy-hitters: #90, #107 (the same change in each): neither merged
- triage-log-templates: #90, #107 (the same change in each): neither merged
- triage-root-cause: #90, #107 (the same change in each): neither merged
- triage-similar-incidents: #90, #107 (the same change in each): neither merged
- vc-data-normalizer: #49, #50 (the same change in each): neither merged
- vc-graph-builder: #49, #50 (the same change in each): neither merged
- vc-query-evaluator: #49, #50 (the same change in each): neither merged
- vc-report-generator: #49, #50 (the same change in each): neither merged
- vc-yc-extractor: #49, #50 (the same change in each): neither merged
- web-log-parser: #49, #50 (the same change in each): neither merged
- whs-handicap-index: #68, #71 (the same change in each): neither merged
- word-ladder: #68, #71 (different changes): neither merged

## PRs that change a task the staff review dropped or marked mergeable

The pull requests open on 2026-12-15 that changed a task already on `origin/student-benchmark` with such a verdict, each task with its verdict and whether that PR's changes to it were merged.

- #48: llm-trace-auditor (unreasonable, merged), prompt-context-packer (unreasonable, merged), retrieval-metrics-auditor (mergeable, merged)
- #49: rrule-expander (unreasonable, not merged), sqlite-query-writer (unreasonable, not merged), vc-data-normalizer (mergeable, not merged), vc-graph-builder (mergeable, not merged), vc-query-evaluator (mergeable, not merged), vc-yc-extractor (mergeable, not merged), web-log-parser (unreasonable, not merged)
- #50: rrule-expander (unreasonable, not merged), sqlite-query-writer (unreasonable, not merged), vc-data-normalizer (mergeable, not merged), vc-graph-builder (mergeable, not merged), vc-query-evaluator (mergeable, not merged), vc-yc-extractor (mergeable, not merged), web-log-parser (unreasonable, not merged)
- #51: energy-corporate-flight-booking (mergeable, merged), shipping-company-flight-booking (mergeable, merged)
- #52: lsh-ast-shingler (mergeable, merged), lsh-band-matcher (mergeable, merged), lsh-markdown-auditor (mergeable, merged), lsh-minhash-signer (mergeable, merged)
- #53: regex-from-examples (unreasonable, merged)
- #55: blackbaud-flight-policy (mergeable, merged), ipa-flight-policy (mergeable, merged), nebraska-flight-policy (mergeable, merged), tamucc-flight-policy (mergeable, merged)
- #56: schema-call-check (unreasonable, merged), tool-index (unreasonable, merged)
- #58: context-trimmer (unreasonable, not merged)
- #64: photo-editor (unreasonable, merged), receipt-top-item (unreasonable, merged), svg-chart-qa (unreasonable, merged)
- #68: shortest-path-grid (unreasonable, not merged)
- #70: concept-cooccurrence-query (unreasonable, not merged), gap-backtest (unreasonable, not merged), gapmap-benchmark-report (unreasonable, not merged), gapmap-concept-clusters (mergeable, not merged), gapmap-rater-agreement (mergeable, not merged), gapmap-venn-regions (mergeable, not merged), tfidf-keyword-extract (unreasonable, not merged)
- #71: deadlock-doctor (unreasonable, not merged), shortest-path-grid (unreasonable, not merged)
- #75: bloom-memory-auditor (unreasonable, not merged), browsing-retry-auditor (unreasonable, not merged), dead-end-escape-route (unreasonable, not merged), navigation-trap-mapper (unreasonable, merged), order-record-repair (unreasonable, merged), simhash-state-dedup (unreasonable, merged)
- #76: bloom-memory-auditor (unreasonable, not merged), browsing-retry-auditor (unreasonable, not merged), dead-end-escape-route (unreasonable, not merged), navigation-trap-mapper (unreasonable, merged), order-record-repair (unreasonable, merged), simhash-state-dedup (unreasonable, merged)
- #77: tonylexfi-drift-plan (mergeable, merged), tonylexfi-evidence-audit (mergeable, merged), tonylexfi-facility-link (unreasonable, merged), tonylexfi-vintage-guard (unreasonable, merged)
- #78: bpe-tokenize (unreasonable, not merged), cipher-crack (duplicates, not merged), model-swap-audit (unreasonable, merged), path-probe (unreasonable, merged)
- #83: catalog-every-source (unreasonable, merged), poisoned-listing (unreasonable, merged), spec-from-openapi (unreasonable, merged), tonylexfi-drift-plan (mergeable, merged), tonylexfi-evidence-audit (mergeable, merged), tonylexfi-facility-link (unreasonable, merged), tonylexfi-vintage-guard (unreasonable, merged)
- #84: concept-cooccurrence-query (unreasonable, not merged), gap-backtest (unreasonable, not merged), gapmap-benchmark-report (unreasonable, not merged), gapmap-concept-clusters (mergeable, not merged), gapmap-rater-agreement (mergeable, not merged), gapmap-venn-regions (mergeable, not merged), tfidf-keyword-extract (unreasonable, not merged)
- #85: dependency-ordering (unreasonable, not merged), json-schema-migration (unreasonable, merged), log-failure-detection (unreasonable, merged), sql-query-repair (unreasonable, merged)
- #87: financial-ratio-evidence-builder (mergeable, merged)
- #89: pt-feedback-memory (unreasonable, merged), pt-news-asof (unreasonable, merged), pt-policy-revision (unreasonable, merged), pt-purged-walkforward (unreasonable, merged), pt-trade-replay (unreasonable, merged)
- #90: triage-blast-radius (unreasonable, not merged), triage-heavy-hitters (unreasonable, not merged), triage-log-templates (unreasonable, not merged), triage-root-cause (unreasonable, not merged), triage-similar-incidents (unreasonable, not merged)
- #97: catalog-every-source (unreasonable, merged), poisoned-listing (unreasonable, merged), spec-from-openapi (unreasonable, merged)
- #98: dns-zone-resolution-simulator (unreasonable, not merged), traffic-light-schedule-evaluator (unreasonable, merged)
- #100: dependency-order-analyzer (unreasonable, not merged)
- #101: pt-feedback-memory (unreasonable, not merged), pt-news-asof (unreasonable, not merged), pt-policy-revision (unreasonable, not merged), pt-purged-walkforward (unreasonable, not merged), pt-trade-replay (unreasonable, not merged)
- #102: memory-pressure-planner (unreasonable, merged), netcode-delay-replay (unreasonable, merged)
- #105: sportsbrief-dedup (mergeable, merged), sportsbrief-factcheck (mergeable, merged), sportsbrief-standings (mergeable, merged), sz-dependency-timeline (mergeable, merged), sz-event-session-groups (unreasonable, merged), sz-free-slot-grid (mergeable, merged), sz-reference-reconcile (mergeable, merged)
- #107: triage-blast-radius (unreasonable, not merged), triage-heavy-hitters (unreasonable, not merged), triage-log-templates (unreasonable, not merged), triage-root-cause (unreasonable, not merged), triage-similar-incidents (unreasonable, not merged)
- #111: pubmed-coauthor-paper-count (mergeable, not merged), pubmed-full-text-available (mergeable, not merged)
