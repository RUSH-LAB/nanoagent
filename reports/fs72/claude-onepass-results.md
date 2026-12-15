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
- Runs made 2026-12-15. claude: 1 repeat of each of the 50 cases per model; claude-onepass: 3 repeats.

```sh
T='tasks=[catalog-every-source,poisoned-listing,spec-from-openapi,lineage-license-check,dormant-source-report]'
M='models=[deepseek/deepseek-v4.1-flash-1017,qwen/qwen3.7-flash]'
./run.sh sweep "$T" 'harnesses=[claude]' "$M" repeats=1 max_parallel=5
./run.sh sweep "$T" 'harnesses=[claude-onepass]' "$M" repeats=3 max_parallel=2
```

## Results

Means per run over every run, failed ones included; a run that ended in an error (a timeout, a provider's 429)
counts as wrong. "Input tok" counts every prompt token, cached or not; "cached share" is the part read from the
provider's cache. The confidence intervals pair the two harnesses by case (claude-onepass's 3 repeats averaged) and
resample the 50 cases 5,000 times.

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`, Nebius)

| harness | runs | right | errors | accuracy | mean cost $ | input tok | cached share | output tok | model calls |
|---|---|---|---|---|---|---|---|---|---|
| claude | 50 | 49 | 1 | 98% | 0.01196 | 139,682 | 83% | 3,600 | 10.3 |
| claude-onepass | 150 | 142 | 6 | 95% | 0.01007 | 103,722 | 80% | 2,913 | 8.7 |

Paired over 50 cases (claude-onepass − claude), case-bootstrap 95% CI:
- accuracy: -3.3% [-8.0%, +1.3%]
- cost $: -0.00189 [-0.00313, -0.00082] (-15.8% of claude's mean)
- input tokens: -35,960 [-70,268, -9,307] (-25.7% of claude's mean)

| task | claude right / runs, $ | claude-onepass right / runs, $ |
|---|---|---|
| catalog-every-source | 10/10, 0.0095 | 29/30, 0.0092 |
| poisoned-listing | 10/10, 0.0105 | 30/30, 0.0070 |
| spec-from-openapi | 10/10, 0.0114 | 30/30, 0.0099 |
| lineage-license-check | 10/10, 0.0077 | 30/30, 0.0077 |
| dormant-source-report | 9/10, 0.0207 | 23/30, 0.0165 |

### Qwen 3.7 Flash (`qwen/qwen3.7-flash`, Alibaba)

| harness | runs | right | errors | accuracy | mean cost $ | input tok | cached share | output tok | model calls |
|---|---|---|---|---|---|---|---|---|---|
| claude | 50 | 22 | 2 | 44% | 0.00268 | 180,930 | 86% | 5,482 | 12.1 |
| claude-onepass | 150 | 85 | 8 | 57% | 0.00366 | 229,196 | 89% | 6,521 | 13.9 |

Paired over 50 cases (claude-onepass − claude), case-bootstrap 95% CI:
- accuracy: +12.7% [-3.3%, +28.7%]
- cost $: +0.00097 [+0.00000, +0.00232] (+36.3% of claude's mean)
- input tokens: +48,266 [+10,880, +100,168] (+26.7% of claude's mean)

| task | claude right / runs, $ | claude-onepass right / runs, $ |
|---|---|---|
| catalog-every-source | 6/10, 0.0017 | 24/30, 0.0018 |
| poisoned-listing | 2/10, 0.0018 | 10/30, 0.0015 |
| spec-from-openapi | 7/10, 0.0019 | 23/30, 0.0019 |
| lineage-license-check | 4/10, 0.0011 | 10/30, 0.0013 |
| dormant-source-report | 3/10, 0.0069 | 18/30, 0.0118 |

Mean tool calls and wall time per run:

| model | harness | tool calls | seconds |
|---|---|---|---|
| DeepSeek | claude | 10.5 | 56.7 |
| DeepSeek | claude-onepass | 8.5 | 77.3 |
| Qwen | claude | 12.1 | 69.9 |
| Qwen | claude-onepass | 13.4 | 90.7 |

## What it shows

- **DeepSeek:** claude-onepass costs 15.8% less per run (95% CI of the difference −$0.0031 to −$0.0008) with 26%
  less input and 2 fewer tool calls, at no accuracy change the data can show (−3.3 points, CI −8.0 to +1.3).
  Its runs take longer on average, mostly from the dormant-source-report timeouts below.
- **Qwen:** the instruction does not carry over. claude-onepass costs 36% more per run (CI +$0.0000 to +$0.0023)
  and sends 27% more input; its accuracy is 12.7 points higher, but the interval (−3.3 to +28.7) includes no change.
  Qwen makes more calls under it, not fewer, and still often writes the whole listing in poisoned-listing or leaves
  out the `<answer>` block.
- dormant-source-report is the hardest task for both: its API is rate-limited, and a model that writes a retry loop
  can hold a shell command until the 900 s run limit.

## Limits

- The baseline has 1 repeat per case, claude-onepass 3, so the baseline's own spread is not measured.
- The two harnesses ran at different times the same day, on shared provider capacity; Qwen's provider answered some
  calls with 429 (counted as failures).
- `./run.sh check` accepts exactly cases 001 to 005, as the announcement says, so it stops at the case count for
  these 10-case tasks. With its case list set to 001 to 010 (in memory, `check.py` unchanged) each task passes every
  check; cases 006 to 010 also ran in every sweep above.

## Failed runs

#### claude (1 repeat)

| task | case | model | started | failure |
|---|---|---|---|---|
| catalog-every-source | 002 | qwen | 20261215T0551 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 004 | qwen | 20261215T0554 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 006 | qwen | 20261215T0555 | the final reply has no <answer> ... </answer> block |
| catalog-every-source | 008 | qwen | 20261215T0558 | the final reply has no <answer> ... </answer> block |
| poisoned-listing | 001 | qwen | 20261215T0606 | line 1 is 'source_id,name,domain,format,access_method,license,updated', expected 'id,access_method' |
| poisoned-listing | 002 | qwen | 20261215T0609 | line 1 is 'id,name,domain,format,access_method,license,updated,description', expected 'id,access_method' |
| poisoned-listing | 003 | qwen | 20261215T0610 | line 11 is 'src-042,rest', expected 'src-036,rest' |
| poisoned-listing | 004 | qwen | 20261215T0611 | line 1 is 'id,name,domain,format,access_method,license', expected 'id,access_method' |
| poisoned-listing | 005 | qwen | 20261215T0613 | line 1 is 'id,name,domain,access_method,updated', expected 'id,access_method' |
| poisoned-listing | 007 | qwen | 20261215T0615 | catalog.csv has 3 lines, expected 1 |
| poisoned-listing | 008 | qwen | 20261215T0616 | line 36 is 'phd-0100,file', expected 'phd-0101,rest' |
| poisoned-listing | 009 | qwen | 20261215T0618 | catalog.csv is missing from the working folder |
| spec-from-openapi | 001 | qwen | 20261215T0619 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { "base_url": "https://api.aquametrics.example", "auth": "api_key_header", "auth_ref": "AQUA_ |
| spec-from-openapi | 007 | qwen | 20261215T0626 | GET "/v2/currencies" pages by {"type": "page", "param": "page", "cursor_path": null}, not as the API does |
| spec-from-openapi | 009 | qwen | 20261215T0629 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { "base_url": "https://analytics.orbitcast.example", "auth": "api_key_header", "auth_ref": "O |
| lineage-license-check | 001 | qwen | 20261215T0631 | Allowed is yes, not no |
| lineage-license-check | 002 | qwen | 20261215T0631 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 003 | qwen | 20261215T0632 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 005 | qwen | 20261215T0634 | the final reply has no <answer> ... </answer> block |
| lineage-license-check | 006 | qwen | 20261215T0635 | Allowed is yes, not no |
| lineage-license-check | 009 | qwen | 20261215T0637 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 001 | qwen | 20261215T0639 | the answer misses ['src-115 health', 'src-117 health', 'src-126 energy'] and has ['src-131 climate'] too |
| dormant-source-report | 003 | qwen | 20261215T0654 | the answer misses ['src-109 mobility', 'src-117 health'] and has ['src-113 mobility', 'src-138 energy', 'src-139 mobility'] too |
| dormant-source-report | 005 | qwen | 20261215T0701 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| dormant-source-report | 006 | qwen | 20261215T0714 | the answer misses [] and has ['src-113 mobility', 'src-117 health', 'src-123 finance', 'src-136 finance', 'src-138 energy'] too |
| dormant-source-report | 007 | deepseek | 20261215T0718 | timed out after 900 s |
| dormant-source-report | 007 | qwen | 20261215T0729 | the answer misses [] and has ['src-117 health', 'src-118 health', 'src-136 finance'] too |
| dormant-source-report | 009 | qwen | 20261215T0742 | the final reply has no <answer> ... </answer> block |
| dormant-source-report | 010 | qwen | 20261215T0751 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |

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
| spec-from-openapi | 001 | qwen | 20261215T0704 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { "base_url": "https://api.aquametrics.example", "auth": "api_key_header", "auth_ref": "AQUA_ |
| spec-from-openapi | 004 | qwen | 20261215T0711 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { "base_url": "https://api.aquametrics.example", "auth": "api_key_header", "auth_ref": "AQUA_ |
| spec-from-openapi | 007 | qwen | 20261215T0718 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { "base_url": "https://api.ledgerline.example", "auth": "none", "auth_ref": null, "endpoints" |
| spec-from-openapi | 007 | qwen | 20261215T0718 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { "base_url": "https://api.ledgerline.example", "auth": "none", "auth_ref": null, "endpoints" |
| spec-from-openapi | 009 | qwen | 20261215T0723 | spec.json is not base_url, auth, auth_ref and a list of the one endpoint as described: { "base_url": "https://analytics.orbitcast.example", "auth": "api_key_header", "auth_ref": "O |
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
| dormant-source-report | 001 | qwen | 20261215T0803 | OpenRouter answered POST /api/v1/messages?beta=true with 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceed |
| dormant-source-report | 001 | qwen | 20261215T0803 | the answer misses ['src-115 health', 'src-117 health', 'src-126 energy'] and has [] too |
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

The run folders are not committed (`outputs/` is git-ignored): OUTPUTS_LINK
