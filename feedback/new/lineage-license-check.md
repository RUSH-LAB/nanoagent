# [ ] lineage-license-check

**Decision:**

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: no: merging #83 conflicts with the staff drop of catalog-every-source (staff commit c6c2e1943 deleted tasks/catalog-every-source; #83, which carries #97, modifies its verifiers: modify/delete conflicts in verifiers/listing.py, sources.py and verifier_001-005.py). Resolving would mean choosing between the staff drop and the student content, so the merge was aborted. #83 also carries #77 (am555's cases 006-010), the claude-onepass harness, a qwen/qwen3.7-flash entry in benchmark/run.py and benchmark/config.yaml, and reports/am555/ and reports/fs72/; none of it is on the branch
- What changed: New task: env/, skill/check-publication-license/SKILL.md, use-cases/001-010.json (each with lineage.yml, a catalog export CSV and a license-compatibility CSV), verifiers/lineage.py and verifier_001-010.py. It decides whether a derived dataset may be published under a license and who must be credited, from its lineage, the catalog and the team's compatibility table
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### PR #97 (Federico-Shih, fs72): fs72: task fixes, two new tasks, and claude-onepass's comparison on them
- Merged: no: #97 holds the same task commits as #83 (every task file in #97 is identical in #83), so it hits the same modify/delete conflict with the staff drop of catalog-every-source (tasks/catalog-every-source/verifiers/listing.py, sources.py, verifier_001-005.py deleted on the branch by staff commit c6c2e1943, modified by the PR); the merge was aborted. It also adds harnesses/claude-onepass, the qwen/qwen3.7-flash model entry and reports/fs72/
- What changed: same task changes as PR #83: New task: env/, skill/check-publication-license/SKILL.md, use-cases/001-010.json (each with lineage.yml, a catalog export CSV and a license-compatibility CSV), verifiers/lineage.py and verifier_001-010.py. It decides whether a derived dataset may be published under a license and who must be credited, from its lineage, the catalog and the team's compatibility table
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:
