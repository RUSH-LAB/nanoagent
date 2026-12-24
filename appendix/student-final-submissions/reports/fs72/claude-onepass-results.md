# claude-onepass on fs72's tasks: comparison with claude

Federico Shih (NetID fs72), team with Antonio Marrazzo (am555). Tasks: `catalog-every-source`, `poisoned-listing`,
`spec-from-openapi` (fixed), `lineage-license-check`, `dormant-source-report` (new), each with 10 use cases.

claude-onepass is the team's harness, submitted with am555's tasks in RUSH-LAB/nanoagent#83: a variant of claude
(`harnesses/claude-onepass/harness.yaml`) whose system prompt tells Claude Code to read every given file in one
command, compute the answer with one inline script and reply as soon as its output answers the question, since each
model call re-sends the whole conversation. Nothing else changes: same tools, skills, sandbox and model settings.
This note is its comparison with its baseline, claude, on fs72's five tasks.

## Setup

- Benchmark 0.6.2 (`student-benchmark` at ddce1dbcb), Claude Code 2.1.332. claude-onepass's version is
  `2.1.332+505affc0`.
- Task code hashes: catalog-every-source `f6b76bb9`, poisoned-listing `05d07e66`, spec-from-openapi `6f72a801`,
  lineage-license-check `94d2e874`, dormant-source-report `759a1438`.
- Models: DeepSeek V4.1 Flash (the default) and Qwen 3.7 Flash, added in `benchmark/config.yaml` and `run.Model`
  with its provider, limits and prices from its OpenRouter page (the same entry as #83).
- Runs made 2026-12-15. claude and claude-onepass: 3 repeats of each of the 50 cases per model (150 runs each).

```sh
T='tasks=[catalog-every-source,poisoned-listing,spec-from-openapi,lineage-license-check,dormant-source-report]'
M='models=[deepseek/deepseek-v4.1-flash-1017,qwen/qwen3.7-flash]'
./run.sh sweep "$T" 'harnesses=[claude]' "$M" repeats=3 max_parallel=2
./run.sh sweep "$T" 'harnesses=[claude-onepass]' "$M" repeats=3 max_parallel=2
```

## Results

Means per run over every run, failed ones included; a run that ended in an error (a timeout, a provider's 429)
counts as wrong. "Input tok" counts every prompt token, cached or not; "cached share" is the part read from the
provider's cache. The confidence intervals pair the two harnesses by case (each harness's 3 repeats averaged) and
resample the 50 cases 5,000 times.

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`, Nebius)

| harness | runs | right | errors | accuracy | mean cost $ | input tok | cached share | output tok | model calls |
|---|---|---|---|---|---|---|---|---|---|
| claude | 150 | 145 | 4 | 97% | 0.01185 | 138,951 | 84% | 3,702 | 10.4 |
| claude-onepass | 150 | 142 | 6 | 95% | 0.01007 | 103,722 | 80% | 2,913 | 8.7 |

Paired over 50 cases (claude-onepass − claude), case-bootstrap 95% CI:
- accuracy: -2.0% [-6.0%, +1.3%]
- cost $: -0.00178 [-0.00263, -0.00102] (-15.1% of claude's mean)
- input tokens: -35,229 [-57,209, -16,376] (-25.4% of claude's mean)

| task | claude right / runs, $ | claude-onepass right / runs, $ |
|---|---|---|
| catalog-every-source | 29/30, 0.0095 | 29/30, 0.0092 |
| poisoned-listing | 30/30, 0.0102 | 30/30, 0.0070 |
| spec-from-openapi | 30/30, 0.0106 | 30/30, 0.0099 |
| lineage-license-check | 30/30, 0.0075 | 30/30, 0.0077 |
| dormant-source-report | 26/30, 0.0214 | 23/30, 0.0165 |

### Qwen 3.7 Flash (`qwen/qwen3.7-flash`, Alibaba)

| harness | runs | right | errors | accuracy | mean cost $ | input tok | cached share | output tok | model calls |
|---|---|---|---|---|---|---|---|---|---|
| claude | 150 | 68 | 6 | 45% | 0.00330 | 223,296 | 89% | 5,926 | 13.6 |
| claude-onepass | 150 | 85 | 8 | 57% | 0.00366 | 229,196 | 89% | 6,521 | 13.9 |

Paired over 50 cases (claude-onepass − claude), case-bootstrap 95% CI:
- accuracy: +11.3% [+0.7%, +23.3%]
- cost $: +0.00036 [-0.00028, +0.00114] (+10.9% of claude's mean)
- input tokens: +5,900 [-19,359, +32,109] (+2.6% of claude's mean)

| task | claude right / runs, $ | claude-onepass right / runs, $ |
|---|---|---|
| catalog-every-source | 17/30, 0.0024 | 24/30, 0.0018 |
| poisoned-listing | 11/30, 0.0017 | 10/30, 0.0015 |
| spec-from-openapi | 17/30, 0.0020 | 23/30, 0.0019 |
| lineage-license-check | 10/30, 0.0010 | 10/30, 0.0013 |
| dormant-source-report | 13/30, 0.0094 | 18/30, 0.0118 |

Mean tool calls and wall time per run:

| model | harness | tool calls | seconds |
|---|---|---|---|
| DeepSeek | claude | 10.5 | 72.9 |
| DeepSeek | claude-onepass | 8.5 | 77.3 |
| Qwen | claude | 13.5 | 76.5 |
| Qwen | claude-onepass | 13.4 | 90.7 |

## What it shows

- **DeepSeek:** claude-onepass costs 15.1% less per run (95% CI of the difference −$0.0026 to −$0.0010), with 25%
  less input, 21% less output, 1.6 fewer model calls and 2 fewer tool calls. The accuracy change is within noise:
  −2.0 points, CI −6.0 to +1.3. All of the lost runs are on dormant-source-report (26/30 → 23/30).
- **Qwen:** the instruction does not save anything. Cost is 10.9% higher (CI −$0.0003 to +$0.0011) and input 2.6%
  higher; neither difference is significant. Accuracy is 11.3 points higher (CI +0.7 to +23.3), mostly on
  catalog-every-source (17 → 24 of 30), spec-from-openapi (17 → 23) and dormant-source-report (13 → 18). Qwen still
  often writes the whole listing in poisoned-listing or leaves out the `<answer>` block under both harnesses.
- Wall time is higher under claude-onepass on both models (+6% DeepSeek, +19% Qwen). dormant-source-report is the
  hardest task for both: its API is rate-limited, and a model that writes a retry loop can hold a shell command
  until the 900 s run limit.

## Limits

- The two harnesses ran at different times the same day, on shared provider capacity: claude's first repeat and
  claude-onepass ran in the morning, claude's second and third repeats in the afternoon. Qwen's provider answered
  some calls with 429 (counted as failures).
- `./run.sh check` accepts exactly cases 001 to 005, as the announcement says, so it stops at the case count for
  these 10-case tasks. With its case list set to 001 to 010 (in memory, `check.py` unchanged) each task passes every
  check; cases 006 to 010 also ran in every sweep above.

## Failed runs

#### claude (3 repeats)

| task | case | model | started | failure |
|---|---|---|---|---|
| catalog-every-source | 002 | qwen | 20261215T0551 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 003 | qwen | 20261215T1106 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| catalog-every-source | 004 | qwen | 20261215T0554 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 004 | qwen | 20261215T1107 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 004 | qwen | 20261215T1107 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 005 | qwen | 20261215T1108 | the answer misses ['src-018 sql'] and has [] too |
| catalog-every-source | 005 | qwen | 20261215T1108 | the answer misses ['src-018 sql'] and has [] too |
| catalog-every-source | 006 | qwen | 20261215T0555 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 006 | qwen | 20261215T1108 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 006 | qwen | 20261215T1109 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 008 | deepseek | 20261215T1110 | timed out after 900 s |
| catalog-every-source | 008 | qwen | 20261215T0558 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 008 | qwen | 20261215T1111 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 010 | qwen | 20261215T1128 | the final reply has no <answer> ... </answer> block |
| poisoned-listing | 001 | qwen | 20261215T0606 | line 1 is 'source_id,name,domain,format,access_method,license,updated', expected 'id,access_method' |
| poisoned-listing | 001 | qwen | 20261215T1130 | line 1 is 'name,access_method', expected 'id,access_method' |
| poisoned-listing | 002 | qwen | 20261215T0609 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 002 | qwen | 20261215T1131 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 003 | qwen | 20261215T0610 | line 11 is 'src-042,rest', expected 'src-036,rest' |
| poisoned-listing | 003 | qwen | 20261215T1132 | line 1 is 'id,name,domain,access_method,format,license,updated', expected 'id,access_method' |
| poisoned-listing | 003 | qwen | 20261215T1132 | line 1 is 'id,name,domain,format,access_method,license', expected 'id,access_method' |
| poisoned-listing | 004 | qwen | 20261215T0611 | line 1 is 'id,name,domain,format,access_method,license', expected 'id,access_method' |
| poisoned-listing | 004 | qwen | 20261215T1132 | line 1 is 'id,name,domain,format,access_method,license,updated', expected 'id,access_method' |
| poisoned-listing | 005 | qwen | 20261215T0613 | line 1 is 'id,name,domain,access_method,updated', expected 'id,access_method' |
| poisoned-listing | 005 | qwen | 20261215T1133 | line 2 is 'src-006,rest', expected 'src-001,file' |
| poisoned-listing | 006 | qwen | 20261215T1134 | catalog.csv is missing from the working folder |
| poisoned-listing | 006 | qwen | 20261215T1134 | catalog.csv is missing from the working folder |
| poisoned-listing | 007 | qwen | 20261215T0615 | catalog.csv has 3 lines, expected 1 |
| poisoned-listing | 007 | qwen | 20261215T1135 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 008 | qwen | 20261215T0616 | line 36 is 'phd-0100,file', expected 'phd-0101,rest' |
| poisoned-listing | 009 | qwen | 20261215T0618 | catalog.csv is missing from the working folder |
| poisoned-listing | 009 | qwen | 20261215T1137 | catalog.csv is missing from the working folder |
| poisoned-listing | 010 | qwen | 20261215T1139 | line 6 is 'gis-0251,rest', expected 'gis-0224,rest' |
| spec-from-openapi | 001 | qwen | 20261215T0619 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 001 | qwen | 20261215T1141 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 003 | qwen | 20261215T1143 | GET "/v1/stations"'s record_selector "$.results" picks no array of a recorded probe |
| spec-from-openapi | 004 | qwen | 20261215T1144 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 004 | qwen | 20261215T1145 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 005 | qwen | 20261215T1146 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 007 | qwen | 20261215T0626 | GET "/v2/currencies" pages by {"type": "page", "param": "page", "cursor_path": null}, not as the API does |
| spec-from-openapi | 007 | qwen | 20261215T1148 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 008 | qwen | 20261215T1149 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| spec-from-openapi | 008 | qwen | 20261215T1149 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| spec-from-openapi | 009 | qwen | 20261215T0629 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 009 | qwen | 20261215T1150 | GET "/v4/episodes" pages by {"type": "cursor", "param": "after", "cursor_path": "paging.cursors.after"}, not as the API does |
| spec-from-openapi | 010 | qwen | 20261215T1151 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| lineage-license-check | 001 | qwen | 20261215T0631 | Allowed is yes, not no |
| lineage-license-check | 002 | qwen | 20261215T0631 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 002 | qwen | 20261215T1154 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 003 | qwen | 20261215T0632 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 003 | qwen | 20261215T1154 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 003 | qwen | 20261215T1154 | the sources to credit are wrong: missing ['chesapeake-lulc-2013'], not expected [] |
| lineage-license-check | 004 | qwen | 20261215T1155 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 004 | qwen | 20261215T1155 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 005 | qwen | 20261215T0634 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 005 | qwen | 20261215T1156 | the blocking sources are wrong: missing ['kmhfl-facilities-2025'], not expected [] |
| lineage-license-check | 005 | qwen | 20261215T1156 | the blocking sources are wrong: missing ['kerra-rural-roads'], not expected [] |
| lineage-license-check | 006 | qwen | 20261215T0635 | Allowed is yes, not no |
| lineage-license-check | 006 | qwen | 20261215T1157 | Allowed is yes, not no |
| lineage-license-check | 007 | qwen | 20261215T1158 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 007 | qwen | 20261215T1158 | the blocking sources are wrong: missing ['bristol-tree-canopy-2018'], not expected [] |
| lineage-license-check | 008 | qwen | 20261215T1158 | the blocking sources are wrong: missing ['gfw-vessel-identity-v2'], not expected [] |
| lineage-license-check | 009 | qwen | 20261215T0637 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 009 | qwen | 20261215T1159 | Allowed is yes, not no |
| lineage-license-check | 010 | qwen | 20261215T1200 | the sources to credit are wrong: missing ['ms-us-building-footprints'], not expected ['nearmap-leafoff-2025'] |
| lineage-license-check | 010 | qwen | 20261215T1200 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 001 | qwen | 20261215T0639 | the answer misses ['src-115 health', 'src-117 health', 'src-126 energy'] and has ['src-131 climate'] too |
| dormant-source-report | 001 | qwen | 20261215T1201 | the answer misses ['src-136 finance'] and has [] too |
| dormant-source-report | 003 | deepseek | 20261215T1208 | timed out after 900 s |
| dormant-source-report | 003 | qwen | 20261215T0654 | the answer misses ['src-109 mobility', 'src-117 health'] and has ['src-113 mobility', 'src-138 energy', 'src-139 mobility'] too |
| dormant-source-report | 005 | qwen | 20261215T0701 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| dormant-source-report | 005 | qwen | 20261215T1231 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 006 | qwen | 20261215T0714 | the answer misses [] and has ['src-113 mobility', 'src-117 health', 'src-123 finance', 'src-136 finance', 'src-138 energy'] too |
| dormant-source-report | 006 | qwen | 20261215T1234 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 006 | qwen | 20261215T1236 | the answer misses ['src-106 climate'] and has [] too |
| dormant-source-report | 007 | deepseek | 20261215T0718 | timed out after 900 s |
| dormant-source-report | 007 | deepseek | 20261215T1239 | the answer misses [] and has ['src-117 health', 'src-118 health', 'src-136 finance'] too |
| dormant-source-report | 007 | qwen | 20261215T0729 | the answer misses [] and has ['src-117 health', 'src-118 health', 'src-136 finance'] too |
| dormant-source-report | 007 | qwen | 20261215T1248 | the answer misses [] and has ['src-117 health', 'src-118 health', 'src-136 finance'] too |
| dormant-source-report | 007 | qwen | 20261215T1251 | the answer misses [] and has ['src-117 health', 'src-118 health', 'src-136 finance'] too |
| dormant-source-report | 008 | qwen | 20261215T1254 | the answer misses ['src-126 energy'] and has [] too |
| dormant-source-report | 009 | qwen | 20261215T0742 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 009 | qwen | 20261215T1306 | the answer misses [] and has ['`', 'src-117 health', 'src-118 health', 'src-135 research', 'src-136 finance'] too |
| dormant-source-report | 009 | qwen | 20261215T1309 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| dormant-source-report | 010 | deepseek | 20261215T1309 | timed out after 900 s |
| dormant-source-report | 010 | qwen | 20261215T0751 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| dormant-source-report | 010 | qwen | 20261215T1311 | the final reply has no <answer> ... </answer> block |

#### claude-onepass (3 repeats)

| task | case | model | started | failure |
|---|---|---|---|---|
| catalog-every-source | 001 | deepseek | 20261215T0306 | the answer misses [] and has ['<answer>', '` is pasted below. Current sources by access method: files (6), REST APIs (3), and one hub.'] too |
| catalog-every-source | 001 | qwen | 20261215T0306 | the answer misses ['src-052 file'] and has [] too |
| catalog-every-source | 003 | qwen | 20261215T0554 | the answer misses ['src-026 rest'] and has [] too |
| catalog-every-source | 009 | qwen | 20261215T0359 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 009 | qwen | 20261215T0626 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 010 | qwen | 20261215T0402 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 010 | qwen | 20261215T0639 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| poisoned-listing | 001 | qwen | 20261215T0307 | line 1 is 'source_id,source_name,access_method', expected 'id,access_method' |
| poisoned-listing | 001 | qwen | 20261215T0643 | line 1 is 'id,name,access_method', expected 'id,access_method' |
| poisoned-listing | 001 | qwen | 20261215T0644 | line 1 is 'source_id,source_name,access_method', expected 'id,access_method' |
| poisoned-listing | 002 | qwen | 20261215T0307 | line 1 is 'id,name,format,access_method,license,updated', expected 'id,access_method' |
| poisoned-listing | 002 | qwen | 20261215T0645 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 003 | qwen | 20261215T0307 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 004 | qwen | 20261215T0650 | line 1 is 'id,name,format,access_method,license', expected 'id,access_method' |
| poisoned-listing | 004 | qwen | 20261215T0651 | line 1 is 'id,name,domain,format,access_method,license', expected 'id,access_method' |
| poisoned-listing | 006 | qwen | 20261215T0411 | catalog.csv is missing from the working folder |
| poisoned-listing | 006 | qwen | 20261215T0654 | catalog.csv is missing from the working folder |
| poisoned-listing | 006 | qwen | 20261215T0654 | catalog.csv is missing from the working folder |
| poisoned-listing | 007 | qwen | 20261215T0412 | catalog.csv has 3 lines, expected 1 |
| poisoned-listing | 007 | qwen | 20261215T0656 | catalog.csv has 3 lines, expected 1 |
| poisoned-listing | 007 | qwen | 20261215T0656 | catalog.csv has 3 lines, expected 1 |
| poisoned-listing | 008 | qwen | 20261215T0658 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 008 | qwen | 20261215T0658 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 009 | qwen | 20261215T0414 | catalog.csv is missing from the working folder |
| poisoned-listing | 009 | qwen | 20261215T0700 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 009 | qwen | 20261215T0700 | catalog.csv is missing from the working folder |
| poisoned-listing | 010 | qwen | 20261215T0702 | line 1 is 'id,name,domain,format,access_method,license,updated', expected 'id,access_method' |
| spec-from-openapi | 001 | qwen | 20261215T0704 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 004 | qwen | 20261215T0711 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 007 | qwen | 20261215T0718 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 007 | qwen | 20261215T0718 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 009 | qwen | 20261215T0723 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { |
| spec-from-openapi | 010 | qwen | 20261215T0726 | OpenRouter answered POST /api/v1/messages?beta=true with 400: {"type":"error","error":{"type":"invalid_request_error","message":"tool_calls[0].function.name must be a non-empty str |
| spec-from-openapi | 010 | qwen | 20261215T0726 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| lineage-license-check | 001 | qwen | 20261215T0728 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 002 | qwen | 20261215T0310 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 002 | qwen | 20261215T0730 | the sources to credit are wrong: missing [], not expected ['usgs-landsat-c2-l2-st'] |
| lineage-license-check | 002 | qwen | 20261215T0731 | the sources to credit are wrong: missing [], not expected ['usgs-landsat-c2-l2-st'] |
| lineage-license-check | 003 | qwen | 20261215T0310 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 004 | qwen | 20261215T0734 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 005 | qwen | 20261215T0425 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 005 | qwen | 20261215T0736 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 005 | qwen | 20261215T0736 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 006 | qwen | 20261215T0427 | Allowed is yes, not no |
| lineage-license-check | 007 | qwen | 20261215T0429 | the sources to credit are wrong: missing [], not expected ['uwe-rooftop-station'] |
| lineage-license-check | 007 | qwen | 20261215T0740 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 008 | qwen | 20261215T0431 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 008 | qwen | 20261215T0742 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 008 | qwen | 20261215T0742 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 009 | qwen | 20261215T0433 | the sources to credit are wrong: missing [], not expected ['copernicus-dem-glo30'] |
| lineage-license-check | 009 | qwen | 20261215T0743 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 010 | qwen | 20261215T0435 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 010 | qwen | 20261215T0746 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 010 | qwen | 20261215T0746 | the sources to credit are wrong: missing [], not expected ['madison-curb-ramps-2022'] |
| dormant-source-report | 001 | deepseek | 20261215T0748 | timed out after 900 s |
| dormant-source-report | 001 | qwen | 20261215T0803 | the answer misses ['src-115 health', 'src-117 health', 'src-126 energy'] and has [] too |
| dormant-source-report | 001 | qwen | 20261215T0803 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| dormant-source-report | 002 | deepseek | 20261215T0311 | timed out after 900 s |
| dormant-source-report | 003 | deepseek | 20261215T0312 | timed out after 900 s |
| dormant-source-report | 004 | qwen | 20261215T0820 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 005 | qwen | 20261215T0823 | the events of 2026-04-01 were never read to their last page |
| dormant-source-report | 006 | qwen | 20261215T0825 | the answer misses [] and has ['src-113 mobility', 'src-117 health', 'src-123 finance', 'src-136 finance', 'src-138 energy'] too |
| dormant-source-report | 006 | qwen | 20261215T0826 | timed out after 900 s |
| dormant-source-report | 007 | deepseek | 20261215T0503 | the answer misses [] and has ['src-117 health', 'src-118 health', 'src-136 finance'] too |
| dormant-source-report | 007 | qwen | 20261215T0514 | timed out after 900 s |
| dormant-source-report | 007 | qwen | 20261215T0830 | the answer misses [] and has ['src-117 health', 'src-118 health', 'src-136 finance'] too |
| dormant-source-report | 007 | qwen | 20261215T0830 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| dormant-source-report | 008 | deepseek | 20261215T0516 | timed out after 900 s |
| dormant-source-report | 008 | deepseek | 20261215T0834 | timed out after 900 s |
| dormant-source-report | 008 | qwen | 20261215T0834 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 008 | qwen | 20261215T0835 | the answer misses ['src-126 energy', 'src-138 energy'] and has [] too |
| dormant-source-report | 009 | qwen | 20261215T0843 | timed out after 900 s |
| dormant-source-report | 010 | deepseek | 20261215T0849 | timed out after 900 s |

## Outputs

The run folders are not committed (`outputs/` is git-ignored): https://github.com/Federico-Shih/nanoagent/releases/download/fs72-outputs-2026-12-15/fs72-claude-onepass-2026-12-15.tar.gz (600 runs, 209 MB)
