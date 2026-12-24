# [ ] gapmap-concept-normalize

**Decision: Technical, merge later. Valuable, but too technical for the released set and not an everyday task (one step of building an evidence gap map for a literature review), but the GapMap steps together are a valuable literature-review helper: clean the topics, group close topics, sort papers into a three-circle Venn diagram to find gaps, and check the raters agree. It is the base the other GapMap tasks in [mergeable/](../../../../feedback/mergeable/) merge into**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, evidence gap mapping

Difficulty: Medium
  - Reason: The agent cleans every keyword of every study in code, in a fixed order (tidy the spelling, apply the synonym list and follow its chains, then turn the last word's plural into a singular), where small details decide the result, such as "studies" becoming "study" but "ties" and "corpus" staying, and it saves the result as a CSV file

Skill summary: A research team surveying a field has a spreadsheet of studies, each with the keywords its authors chose, such as "NLP", "Natural Language Processing" and "Datasets"; it cleans every keyword into one standard topic name (tidies the spelling, applies the team's list of synonyms, and if asked turns plurals into singulars), so "NLP" and "Natural Language Processing" both become "natural language processing", and saves each study with its cleaned topics

Background (non-technical general description): An evidence gap map is a chart used in fields such as development and health policy that shows which topics have been studied and where evidence is missing. Studies are labelled with author keywords that vary in spelling, wording and plurals, so a team cleans them into one standard set of concepts before counting. The people doing this are research teams building the map

## [ ] Task prompt

- Example: Here's the screening export for our evidence gap map and the team's synonym list. Can you turn the author keywords into clean concepts the usual way, merging plurals, and save it as concepts.csv?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone building an evidence gap map can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any screening export and synonym list
- Reasonable: Yes
  - Reason: Review teams really do clean authors' keywords into standard topics, but it is a technical step of a research method, not an everyday need
- Why this specific skill: It fixes one cleaning recipe (tidy, synonyms with their chains, plurals) so the result is the same every time, with the team's synonym list given as a file
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the saved CSV the prompt asks for. The expected file comes from a solver in verifiers/ (rules.py expected_papers) run on the case's export and synonyms, and on the three papers typed in the prompt for case 005. The header, the row order and the joining by a semicolon and space are in the skill's Output format
- Too vague, what it would miss: Not too vague; every row's concepts must match exactly and the study count must be right
- Corner cases: A study with no concepts written as just the id with no comma (E2 in case 003) gives a row of one cell and would be rejected against the two cell row. The check also ignores blank lines, spaces around cells and a BOM, which the skill does not mention

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #70 (rachelyin17, yt52): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); the skill and solver are unchanged
- Review points it touches: Task prompt: five more examples (graph survey, urban sensing, scraped keywords, clinical LM, a Q3 export, each with a synonyms.csv). Verifier: the new verifiers use the existing shared solver; with the cases in place the 10-case check passes. Decision (technical, merge later): unchanged by this PR
- Your update:

### PR #84 (ishity, yt52): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); the skill and solver are unchanged
- Review points it touches: Task prompt: five more examples (graph survey, urban sensing, scraped keywords, clinical LM, a Q3 export, each with a synonyms.csv). Verifier: the new verifiers use the existing shared solver; with the cases in place the 10-case check passes. Decision (technical, merge later): unchanged by this PR
- Your update:
