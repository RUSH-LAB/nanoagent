# [ ] dead-end-escape-route

**Decision: Drop. The account website is a made-up program that exists only in this task, so the job is really a maze search (explore pages, avoid the traps, find the shortest path), a general coding exercise; a real version would need live company websites that cannot be checked by code**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, web portal navigation

Skill summary: It clicks through a pretend website (a small program in the skill that only answers "look" and "click") to reach the page the person wants, such as "Upgrade Confirmed", without clicking the buttons the person says broke last time, and then writes down the shortest list of clicks to get there

Background (non-technical general description): Company account websites, for billing, support tickets or insurance, often have confusing menus, buttons that show an error, and pages you cannot get back out of. People sometimes ask someone else to click through for them and to write down the steps for next time. In this task the website is not real: it is a small made-up program that pretends to be one

## [ ] Task prompt

- Example: Can you get our analytics plan upgraded to Business? The account portal is open on my machine. I tried on Friday and it was a mess: the Express Upgrade button on the Current Plan page just errored, Apply Promo Code on the Review Upgrade page errored too, and when I clicked Talk to Sales on Compare Plans it dumped me into a demo booking screen I couldn't get out of. Once it says Upgrade Confirmed, write down the quickest way there so finance can do it themselves next year.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the portal program in the skill's folder and its session record, which is the only way to click through the portal
    - Why bundle: Anyone who needs to reach a page in an account portal while avoiding links that failed can use it, and it can work with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any portal and any set of failed links, not just these five prompts
- Reasonable: No
  - Reason: The website is a made-up program, so the job is a maze search, not a real portal
- Why this specific skill: The portal can only be driven through the skill's tools/portal.py, and the rules about failed links and the shortest route are in the skill
- Could other common skills do it: No
  - Reason: The portal has no other interface, the agent only gets the skill and the session, so no common skill can click through it

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for: the portal ends on the target page by recorded clicks only, none on a failed link, and the answer is a shortest route. The shortest route is computed by breadth-first search over the case's own session.bin, and the failed links are the ones the prompt names. The link-name list in the answer is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it replays the click record and compares the session with it, checks the final page, and rejects any route with a wrong link name, a broken link or more clicks than the shortest
- Corner cases: Any one of several equally short routes is accepted, as the skill says. Link names are compared exactly, so a changed capital letter is rejected. Extra clicks in the portal are accepted as long as it ends on the target and no failed link was clicked

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #75 (howardlinn, cc365): Tasks (cc365, cl330): fixes and use cases 006–010 for our ten tasks

- Merged: no, for this task: staff removed it from tasks/ as a drop, and the merge of #75 keeps that removal (the PR's changes here are left out: a modify/delete conflict on bloom-memory-auditor's verifiers/audit.py, and new files only for the other two); the rest of #75 is merged
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py), including a failed link that would reach the target, for a task staff already removed from tasks/
- Review points it touches: Decision (drop: a maze search on a made-up website): not addressed; its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:

### PR #76 (howardlinn, cc365): Harness pi-already-tried, gpt-oss-120b model, and report (cc365, cl330)

- Merged: no, for this task: as in #75, staff's removal is kept; the rest of #76 is merged
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py), including a failed link that would reach the target, for a task staff already removed from tasks/
- Review points it touches: Decision (drop: a maze search on a made-up website): not addressed; its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:
