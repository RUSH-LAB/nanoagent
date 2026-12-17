# [ ] transit-fare-check

**Decision: Revise. A real everyday need (checking what a transit card should have charged, with peak fares, transfers, refunds and daily and weekly caps) and ten distinct cases, but the three networks (Harbour Bay, Kestrel Ridge, Valemont Metro) and their fares pages and trip exports are invented. Rebuild every case on real networks: their real published fares pages (for example Sydney Opal, New York OMNY, London Oyster, Auckland HOP, Bay Area Clipper) and their apps' actual trip-history export formats, with the verifier reading them.**

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, public transit fares

Difficulty: Easy
  - Reason: One short script over a CSV and five numbers from an HTML page; the traps are peak windows (start included, end excluded, weekends off-peak), the transfer limit measured from the journey's first leg, refunded legs, and daily then Monday-to-Sunday weekly caps. The PR's Codex pilot got 10/10 with 6.4 tool calls on average

Skill summary: A rider asks what their card should have charged on each travel day; it reads each leg's mode, zones and start time from the trip history, prices it peak or off-peak from the fares page, groups legs into journeys within the transfer time (paying the dearest leg), drops refunded legs and applies the daily and weekly caps; for example, a week of 3-zone peak train commutes on Harbour Bay hits the $15.00 daily cap on the days with an evening trip

Background (non-technical general description): Many cities' transit cards charge per ride but promise that you never pay more than a set amount per day or per week, and that changing buses or trains within an hour counts as one trip. Riders who want to check their bill, or claim travel costs from work, have only the trip list from the app and the fares page, and working out the right charge by hand is fiddly. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Valemont Metro took $151.00 from my bank account for these three weeks of trips, which seems like a lot. I've attached my trip history and their fares page. What should I have been charged each day, and in total?
- Natural or too structured: Natural
  - Reason: Short requests in each rider's own situation (a new commuter, a freelancer invoicing clients, an expense claim, a partner's forwarded request, a disputed bank charge) with the export and the saved page attached; no rule is restated. The networks are fictional, but their pages and exports look like real ones

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Fare capping with transfers is how many real card systems work (e.g. tap-and-go networks with daily and weekly caps); anyone checking a card bill could use it, together with other money skills
- Unique and specific to the task prompt: No
  - Reason: It works for any network whose fares page gives a mode-and-zones table, peak windows, a transfer time and daily and weekly caps
- Reasonable: Yes
  - Reason: The rules are the ones such a fares page states; the skill only settles what a page leaves open (window ends, "exactly at the limit", measuring from the first leg, a week starting before the history)
- Why this specific skill: It turns a raw trip list into the charge per day that the operator's rules imply, so every answer is judged the same way
- Could other common skills do it: Partly
  - Reason: A general spreadsheet or calculation skill could sum fares, but would not know the journey grouping, the order of daily and weekly caps or the window boundaries

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/fares.py reads each case's own fares page (fare table, peak windows, transfer time, caps, each required to appear exactly once, :21-44) and trip history (:47-53), groups journeys from the first leg, caps per day then per Monday-to-Sunday week (:63-81) and compares every day line and the total to the cent (:98-108). Standard library only; each rule it applies is stated in SKILL.md
- Too vague, what it would miss: Not too vague; every travel day and the total must match exactly, in order, and refunded-only dates must be absent
- Corner cases: The page is parsed by regexes tied to this exact HTML wording, so it fails loudly rather than silently if a page changes. A leg's peak price is used inside a journey whose first leg was off-peak, as the skill says ("a journey costs the fare of its dearest leg"). Answer lines are compared after collapsing whitespace around the first colon; a `$` sign or `15` instead of `15.00` fails, as the skill's format says

Feedback from human on verifiers:

## Updates from student PRs

### PR #53 (Easy-Bob, zs56): Tasks: use cases 006-010 for four tasks and the new transit-fare-check task (zs56)
- Merged: yes
- What changed: new task. Skill check-transit-fares: check a transit card's charges against a network's fares page (peak windows, transfers, refunded legs, daily and weekly caps). 10 cases on three fictional networks (Harbour Bay, Kestrel Ridge, Valemont Metro), each with a fares page (HTML) and a trip history (CSV); shared solver verifiers/fares.py (standard library only); env/ with no dependencies.
- Review points it touches: every field is new (no earlier review).
  - Verifier: EXPECTED computed by fares.py from each case's fares page and trip history; no model.
  - Difficulty: PR's Codex pilot 10/10 right, 6.4 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 on three fictional networks (Harbour Bay 001/005/006, Kestrel Ridge 002/003/007/008/009, Valemont 004/010), 1 to 3 weeks each. Mutating the solver shows which mistakes each case catches: 001 daily cap, weekends off-peak, peak start included; 003 peak end excluded, measuring from the previous leg, a rolling week; 004 refund, chaining, both caps; 005 eleven multi-leg journeys and a transfer exactly at 60 minutes; 006 a period starting on a Sunday, both caps, the exact limit; 009 and 010 combine nearly every trap. Weak cases: 002 catches only the refund (no transfer, peak boundary or cap matters); 007 and 008 are near copies (Kestrel Ridge, the same train commute at the same minute every weekday, two weeks, only the weekly cap and transfers matter); 006's refunded leg (Sun 8 Nov 16:25, `use-cases/files/006/harbour-bay-trip-history.csv:22`) falls in a week already at its cap, so counting it changes nothing although verifier_006's docstring lists it as a trap
- New problems: none beyond the weak cases above; `./run.sh check task=transit-fare-check` fails only on the expected "exactly 001.json ... 005.json" line
- **Suggested decision: done** — move from new to done: a natural everyday request, a complete skill and a code-computed verifier; 002, 007/008 and 006's refund could be made to catch more mistakes, but the set as a whole covers every rule.
