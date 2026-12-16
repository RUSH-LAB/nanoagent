# [ ] tonylexfi-facility-link

**Decision: Drop. The hard part, working out that differently written names and addresses are the same facility, is already done by the team's own cleaning script before the task starts, so what is left is a simple lookup (the facility's ID number, else the cleaned name, address and ZIP, linked only when exactly one matches) that any spreadsheet or database does; data-analyst work**

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, healthcare facilities

Skill summary: It links each record in an incoming facility list to the right facility in the master list, and leaves a record unlinked when no single confident match exists

Background (non-technical general description): Healthcare analysts often combine lists of facilities such as nursing homes from different sources like licensing boards and surveys, which requires deciding which records describe the same facility. In the United States, Medicare-certified facilities are identified by a CMS Certification Number (CCN), run by the Centers for Medicare and Medicaid Services. The work of linking records, and knowing when not to guess, is called record linkage

## [ ] Task prompt

- Example: This quarter's hospital licensing feed from the state came in and I've already run it through our key prep, same as the master. Can you link each record to our facility master? Both exports are attached. Anything you can't link with confidence, just say so.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the team's own key-prep step that adds Name Key and Address Key, and its rule that the CCN decides alone
    - Why bundle: Any analyst linking an incoming feed to a master list can use it, and it can work together with other data skills
- Unique and specific to the task prompt: No
  - Reason: It works for any facility feed and master in this format
- Reasonable: No
  - Reason: The matching is already done by the team's script; what is left is a simple lookup
- Why this specific skill: The linking depends on the CCN overriding the keys, all three keys needed, and abstaining unless exactly one match
- Could other common skills do it: No
  - Reason: Other skills would fuzzy match on names, which the rules forbid, and the CCN and abstain rules exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the link for each record as the prompt asks. The expected lines are computed by rules.expected from the case's master and feed CSVs. The line format is stated in the skill
- Too vague, what it would miss: Not too vague; every record line is compared exactly, including ambiguous and unmatched
- Corner cases: Records are sorted as text by id (rules.py:3), so ids such as R9 and R10 would come in a different order from a numeric one; the cases use same width ids, so none found. A CCN of only spaces would count as given because it is not stripped

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: no: merging #83 conflicts with the staff drop of catalog-every-source (staff commit c6c2e1943 deleted tasks/catalog-every-source; #83, which carries #97, modifies its verifiers: modify/delete conflicts in verifiers/listing.py, sources.py and verifier_001-005.py). Resolving would mean choosing between the staff drop and the student content, so the merge was aborted. #83 also carries #77 (am555's cases 006-010), the claude-onepass harness, a qwen/qwen3.7-flash entry in benchmark/run.py and benchmark/config.yaml, and reports/am555/ and reports/fs72/; none of it is on the branch
- What changed: use-cases/006-010.json added, each with facility_master.csv and incoming_feed.csv, verifiers/verifier_006-010.py added, each computing EXPECTED with link.link_lines from the case's files. Skill and link.py unchanged
- Review points it touches: Decision (Drop: the matching is done by the team's key prep, leaving a simple lookup): the new prompts still say the feed already went through key prep; the drop reason is not addressed. Verifier: unchanged; the text sort of ids the review notes is unchanged
- Your update:

### PR #77 (tonylexfi, am555): tonylexfi tasks: use cases 006–010 for five tasks (am555)

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py): a CCN that lost its leading zero, a ZIP+4, a duplicate master listing, a CCN pointing away from the keys, a CCN two sites share, an address key off by a suite, a renamed hospital under the same CCN; skill and solver unchanged
- Review points it touches: Decision (drop: the matching is already done by the team's cleaning script, leaving a lookup): not addressed; the new prompts still say the records went through key prep. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:
