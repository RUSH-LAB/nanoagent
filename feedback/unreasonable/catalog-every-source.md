# [ ] catalog-every-source

**Decision: Drop. The skill only fits this one invented catalog and its paging tool; the work is scripting an API, a coding task, not something a person needs in daily life**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, data catalog

Skill summary: It goes through a team's list of datasets one page at a time and finds every dataset that fits what someone asked for, such as "climate data, free to use, updated since 2020", skipping old entries that have been replaced

Background (non-technical general description): A data team keeps a list of all the datasets it can use, a bit like a library catalog: for each one it notes the topic, the file type, the license and how to get it. When someone needs, say, all climate data the team is allowed to share, they look it up in this list. The list is long and can only be read a page at a time, and if you ask for pages too fast it makes you wait. Some entries are old versions that have been replaced by newer ones and should not be counted. How to read the list is summarized in the skill

## [ ] Task prompt

- Example: Can you go through our data catalog and list every current climate source, with how each one is accessed? I'm putting together the inventory for the climate team.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill only works with the team's own data catalog and its paging API, with its rate limit and its outdated listings
    - Why bundle: Anyone on the data team can use it to list sources by domain, format, access method or license, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about which sources the catalog holds, not just this prompt
- Reasonable: No
  - Reason: It only fits one invented catalog and its tool; a real person would use the catalog's search or a short script
- Why this specific skill: The agent needs the catalog's own API rules: the cursor, the rate limit wait and that outdated listings must be dropped
- Could other common skills do it: No
  - Reason: The catalog is only reachable through the skill's tool and the run has no internet access, so no other skill knows how to read it

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the list of ids and access methods the prompt asks for. The expected list comes from a solver in verifiers/sources.py that filters the case's own catalog.json (listing.py:35, sources.py:matching), not a pasted answer. It also checks the catalog's record that every asked domain was read to its last page and that nothing in .catalog was edited, and the skill's Output format and rules state both
- Too vague, what it would miss: Not too vague; it compares the sorted answer lines exactly (listing.py:check_catalog), so a missing source, an outdated source, a wrong access method or a duplicate line is rejected, and skipping a page fails the record check
- Corner cases: None found; the empty result is written None as the skill says, and a prompt that names no domain (use case 003) needs all six domains read, which the check handles

Feedback from human on verifiers:

TBA
