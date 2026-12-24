# [ ] simhash-state-dedup

**Decision: Drop. Developer-only work for a site-crawling tool; the skill spells out the whole SimHash recipe (hash each word, add up the bits, link fingerprints at most 6 bits apart, group the links), so it is a coding exercise any model can do without it, with the author's own threshold on made-up snapshots**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, web crawling

Skill summary: A web crawler saves many snapshots of pages; it groups snapshots that show the same page and differ only in things like ads, clocks or login codes

Background (non-technical general description): SimHash is a well-known technique, used for example in web search for near-duplicate detection, that boils a document down to a short fingerprint so that very similar documents get similar fingerprints. Here it is applied to snapshots of a web page's structure, the kind collected when automated tools explore a website, so that captures differing only in ads, clocks or session ids are treated as the same page state

## [ ] Task prompt

- Example: The crawler captured these snapshots of the checkout flow, one accessibility tree each. Some are the same screen with a different ad or clock. Can you group them into page states with our SimHash rule?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the team's own SimHash rule: SHA-256 token hashes, a distance of at most 6 and chained groups
    - Why bundle: Anyone who runs a crawler or a state graph can use it, and it can work together with other crawling skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of page snapshots in this format
- Reasonable: No
  - Reason: Developer-only coding exercise with an invented threshold on made-up snapshots
- Why this specific skill: The exact SimHash recipe and the threshold are the team's own and are only in the skill
- Could other common skills do it: No
  - Reason: Other skills would not know this exact hash, bit rule and threshold, so their groups could differ from the team's

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the page states the prompt asks for. The expected groups are computed in verifiers/states.py by the same SimHash, Hamming distance and connected groups the skill states, from the case's snapshot files. The line format and the order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, so a wrongly merged or split state fails
- Corner cases: None found; a pair exactly 6 apart is linked (case 001 tests it) and chains are handled by the union step. Case 003 asks how many states there are, but the format has no count line, so only the groups are checked

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #75 (howardlinn, cc365): Tasks (cc365, cl330): fixes and use cases 006–010 for our ten tasks

- Merged: yes (the merge keeps staff's removal of bloom-memory-auditor, browsing-retry-auditor and dead-end-escape-route)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (Traditional Chinese snapshots indented with tabs, chains of near-duplicates); SKILL.md now says "A to Z" means plain character order, comparing ids as text
- Review points it touches: Decision (drop: the skill spells out the whole SimHash recipe, made-up snapshots): not addressed. Skills: the sort-order sentence. Verifier: the 10-case check passes on the merged branch
- Your update:

### PR #76 (howardlinn, cc365): Harness pi-already-tried, gpt-oss-120b model, and report (cc365, cl330)

- Merged: yes: its task changes are those of #75; its own part is the pi variant harnesses/pi-already-tried and reports/cc365; benchmark/config.yaml and run.py keep the openai/gpt-oss-120b entry already on the branch
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (Traditional Chinese snapshots indented with tabs, chains of near-duplicates); SKILL.md now says "A to Z" means plain character order, comparing ids as text
- Review points it touches: Decision (drop: the skill spells out the whole SimHash recipe, made-up snapshots): not addressed. Skills: the sort-order sentence. Verifier: the 10-case check passes on the merged branch
- Your update:
