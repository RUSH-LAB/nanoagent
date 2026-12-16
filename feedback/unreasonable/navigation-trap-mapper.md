# [ ] navigation-trap-mapper

**Decision: Drop. Not a daily task: finding the pages of a website that cannot lead to a target page is a job for web teams, and with the crawler's link list in hand it is a textbook graph exercise (everything reachable from the home page minus everything that can reach the target) any model can do with a short script without the skill; the sites are made up**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, website navigation

Skill summary: A website team wants every page of their site or app to lead, through some clicks, to one important page, such as the "Contact support" form; they ran a crawler tool that lists every link on the site ("the Help page links to Getting started", and so on) and ask which pages a visitor can reach from the home page but then get stuck on, with no clicks that ever lead to that important page; for example, in the LedgerLoft accounting app, the Help pages, the invoice print page and the Privacy and Terms pages can be reached from the home page, but none of them has any path to "Contact support"

Background (non-technical general description): Website owners and SEO specialists use crawler tools that visit a site and export every link between its pages. From that export they can see how visitors move around the site, and which pages lead them away from an important page, such as a sign-up or product page, with no way to get there. Fixing those dead ends helps visitors and search rankings

## [ ] Task prompt

- Example: We're relaunching support next month and I want every screen in LedgerLoft to have a way through to the support form. I had our crawler map the app overnight and the outlinks export is attached. Which pages can a customer get to from the home page but then never reach the Support ticket page from, no matter what they click?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the crawler's all_outlinks.csv export format and on the skill's own meaning of a dead end page
    - Why bundle: Anyone who runs a website can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any site export and any target page
- Reasonable: No
  - Reason: It is not a daily task, and the work is a textbook graph exercise
- Why this specific skill: It defines a dead end as reachable from the home page and unable to reach the target, with unreachable pages never counted
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the pages the prompt asks for. The expected set is computed by solve() in verifiers/navmap.py from each case's all_outlinks.csv with forward and backward search (traps in checks.py); the start and target URLs are typed in from the prompt. The full URL per line and none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the whole set of URLs exactly, so a missing or extra page fails
- Corner cases: A correct set with one URL repeated is rejected (navmap.py check), though the skill does not forbid repeats; URLs must match the export character for character

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #75 (howardlinn, cc365): Tasks (cc365, cl330): fixes and use cases 006–010 for our ten tasks

- Merged: yes (the merge keeps staff's removal of bloom-memory-auditor, browsing-retry-auditor and dead-end-escape-route)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); SKILL.md now says two URLs that differ in any way (a query string, a trailing slash) are two pages; the solver verifiers/navmap.py answers `none` when there are no trap pages (case 006)
- Review points it touches: Decision (drop: a textbook graph exercise for web teams): not addressed. Skills: one new rule on URL identity. Verifier: solver change for the no-trap case; the 10-case check passes on the merged branch
- Your update:

### PR #76 (howardlinn, cc365): Harness pi-already-tried, gpt-oss-120b model, and report (cc365, cl330)

- Merged: yes: its task changes are those of #75; its own part is the pi variant harnesses/pi-already-tried and reports/cc365; benchmark/config.yaml and run.py keep the openai/gpt-oss-120b entry already on the branch
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); SKILL.md now says two URLs that differ in any way (a query string, a trailing slash) are two pages; the solver verifiers/navmap.py answers `none` when there are no trap pages (case 006)
- Review points it touches: Decision (drop: a textbook graph exercise for web teams): not addressed. Skills: one new rule on URL identity. Verifier: solver change for the no-trap case; the 10-case check passes on the merged branch
- Your update:
