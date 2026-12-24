# [ ] dns-zone-resolution-simulator

**Decision: Drop. This is a technical job only for IT admins, not an everyday need, and following the forwarding entries in a DNS settings file is a lookup-table coding exercise any model can do without the skill; the DNS server software already comes with tools that answer these lookups exactly**

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, DNS records

Skill summary: Before a company publishes new settings for its website names, it reads the settings file and works out what each name will lead to: the server address, a "this name exists but has no address of that kind", a "no such name", or a loop where names forward to each other forever; for example "www.example.org forwards to web.example.org, whose address is 10.0.0.9"

Background (non-technical general description): Every website name, such as www.example.org, is turned into a server address by the internet's naming system (DNS), a bit like a phone book. Each company keeps the entries for its own names in a settings file in a standard format: some names have an address, and some just forward to another name. A small typo, such as a missing dot at the end of a forwarding entry, can make a name stop working, so the people who run these files check what each name will lead to before publishing changes

## [ ] Task prompt

- Example: Sanity check before I reload bind with the new db.example.org. What will an A lookup for cdn.example.org return, and AAAA for www.example.org, A for shop.example.org and A for www.example.org?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any DNS admin can use it with a BIND zone file, and it can work together with other DNS or deployment skills
- Unique and specific to the task prompt: No
  - Reason: It works for any BIND zone file and any list of A and AAAA lookups
- Reasonable: No
  - Reason: It is a technical job only for IT admins, and their DNS tools already answer these lookups
- Why this specific skill: The skill fixes how names are read (relative CNAME targets), the lookup steps, the loop rule and the numeric address order
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one line per lookup, which is what the prompt asks. The expected lines are computed from the case's own zone file by a BIND-style parser and simulate_dns_resolution, with the lookups typed from the prompt, not pasted. The answer form and the numeric address order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, so a wrong status, a wrong canonical name or an address list in text order is rejected
- Corner cases: None found; the parser asserts that a NXDOMAIN name is not an empty non-terminal, which a real server would call NODATA, so the cases avoid it. Addresses are compared as the zone writes them, as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #98 (raghavbollam, rrb6): Raghav Reddy Bollam (rrb6) - task submissions
- Merged: no: the task was dropped (unreasonable/) and its folder deleted by staff in bccb901fe after the PR's base; the PR adds cases 006-010 to it without addressing the drop reason, so merging them would recreate a folder with no skill, env or 001-005 (./run.sh check task=dns-zone-resolution-simulator: "problem: skill/ must hold exactly one <name>/SKILL.md, not 0"). These files were left out and the deletion kept; the rest of PR #98 is merged
- What changed: use-cases/006-010.json with files/ (playhouse.zone, freight.zone, radio.zone, festival.zone, tiles.zone) and verifiers/verifier_006-010.py: A/AAAA lookups through CNAME chains on BIND zone files; 008 mixed-case names (Feed.Radio.Example), 009 a captioner added to a live pool
- Review points it touches: Decision: unchanged, the task stays dropped and deleted; nothing in the PR addresses its reason (a technical job only for IT admins; DNS tools already answer these lookups)
- Your update:
