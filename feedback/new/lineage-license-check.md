# [ ] lineage-license-check

**Decision (suggested by AI): done. Ten different organisations' lineage files with a decoy dataset, a superseded source, an uncatalogued or unlicensed source or a team-specific table rule in each case; the answer is computed from the case's own files by one shared walker, and every rule it applies is in the skill**

Author: Federico Shih (fs72), team of am555
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: rule application, data licensing

Difficulty: Easy
  - Reason: Walking a YAML lineage of 5-10 datasets and looking up 5-10 licenses in a small table; the traps are datasets not reached, superseded sources, sources the table cannot clear and team rules that differ from general license knowledge. The team's pilot (reports/fs72/claude-onepass-results.md:53,73) had DeepSeek V4.1 Flash 30/30 and Qwen 3.7 Flash 10/30, Qwen's misses mostly a missing <answer> block

Skill summary: Decides whether a team's derived dataset may be published under a given license, by walking its lineage down to the external sources and checking each source's catalog license in the team's compatibility table, and lists the blocking sources and the sources to credit

Background (non-technical general description): A data team builds datasets from other datasets and from outside sources (government statistics, OpenStreetMap, vendor data), each with its own license. Before publishing a dataset openly, someone must check that every source that really went into it allows the chosen license and collect the credits the sources require. The team keeps a file of what was built from what, a catalog of the sources and their licenses, and its own table of which licenses can go into which releases

## [ ] Task prompt

- Example: Hey, we're about to put the 2025 bike share station demand dataset on the city's open data portal under CC BY. Is that OK license-wise, and who has to be credited on the dataset page? The lineage file, the catalog export and our license compatibility sheet are attached.
- Natural or too structured: Natural
  - Reason: Each prompt is a short request in its setting's own words (a forwarded message in 005, a reviewer's request in 008, an OSM import in 010) naming the license informally ("CC BY", "the Open Government Licence"); files carry each team's own names and extra columns

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any data team with a lineage manifest, a catalog and a compatibility table can use it before any release
- Unique and specific to the task prompt: No
  - Reason: It covers any dataset and any target license; the decisions come from the team's table, not from the skill
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It fixes the rules a general answer gets wrong: the team's table overrides general license knowledge, a superseded source still binds its own license, an unlicensed or uncatalogued source blocks and is not credited, and each source counts once
- Could other common skills do it: No
  - Reason: A general license skill would answer from license law (e.g. that ODbL cannot go into CC BY, which case 006's table overrides)

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/lineage.py solve() reads each case's manifest, catalog and table and computes Allowed, Blocking and Credit; check() compares the Allowed value and the Blocking and Credit sets of the last <answer> block. Only the dataset title and the target column are typed per case (verifier_00N.py), from the prompt. Every rule it applies is in the skill
- Too vague, what it would miss: Not too vague; every blocking source and every credit must match exactly, order free
- Corner cases: Source ids are compared case-sensitively and must match the manifest's spelling, as the skill says. Commented-out inputs (009/lineage.yml:31) are skipped by the YAML parser, as the skill says. Otherwise none found

Feedback from human on verifiers:

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: yes, with the conflict resolved by keeping the staff deletion of tasks/catalog-every-source (its files from the PR were removed); benchmark/config.yaml and run.py keep both openai/gpt-oss-120b and the PR's qwen/qwen3.7-flash, and harnesses/claude-onepass and reports/am555/, reports/fs72/ are in. Checks on the merged result: uv run ruff check . passes; ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task), and check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: New task: env/, skill/check-publication-license/SKILL.md, use-cases/001-010.json (each with lineage.yml, a catalog export CSV and a license-compatibility CSV), verifiers/lineage.py and verifier_001-010.py. It decides whether a derived dataset may be published under a license and who must be credited, from its lineage, the catalog and the team's compatibility table
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### PR #97 (Federico-Shih, fs72): fs72: task fixes, two new tasks, and claude-onepass's comparison on them
- Merged: yes, through PR #83: every commit of #97 is in #83, so after #83's merge nothing of #97 was left to merge
- What changed: same task changes as PR #83: New task: env/, skill/check-publication-license/SKILL.md, use-cases/001-010.json (each with lineage.yml, a catalog export CSV and a license-compatibility CSV), verifiers/lineage.py and verifier_001-010.py. It decides whether a derived dataset may be published under a license and who must be credited, from its lineage, the catalog and the team's compatibility table
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 are ten different organisations (Portland bike share, Greater Manchester heat index, Chesapeake stream report, Kansas drought panel, Kenya health access, Toronto newsroom, Bristol council, North Sea shipping lab, Irish pollinator map, Madison sidewalks), each with its own catalog columns and its own table. The traps differ: superseded source whose replacement has another license (003, 006, 008, 010), uncatalogued source id (005 kmhfl-facilities-2025), empty license and a license not in the table (007), team-specific table rules (006 ODbL clears CC BY as produced work; 008 proprietary needs credit; 010 CC BY does not clear ODbL), commented-out input (009). Sources and publishers are real; some licenses are set by the case (e.g. CMC relicensing in 003), which the team's table makes self-consistent. Weakest: 004, all reached sources CC0, so the superseded NLCD pair (both CC0) changes nothing and only the decoy datasets (farm_finance_survey, irrigation_wells_map) can change the answer.
- New problems: none. ./run.sh check task=lineage-license-check fails only on the 001-005 rule, expected for a 10-case task.
- **Suggested decision: done** — move from new to done; natural prompts, real-looking files per case and a code-computed verifier whose rules are all in the skill. Easy for strong models (DeepSeek 30/30 in the team's pilot).
