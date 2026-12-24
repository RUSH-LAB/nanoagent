# [ ] ce52-byte-fragment-rebuilder

**Decision: Drop. The download format is invented and real downloaders resume or reassemble files themselves; merging byte ranges is a short coding exercise any model can do without the skill, not something a person needs in daily life**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, file downloads

Skill summary: It rebuilds a file from the pieces an interrupted download left behind and reports which parts are missing and where the pieces disagree

Background (non-technical general description): Download tools often fetch a large file in separate byte ranges over several connections, saving each piece separately so an interrupted download can resume. When one fails partway, someone has to work out which pieces are present, which bytes are still missing and where pieces disagree, which is the job of a developer or sysadmin recovering a half-finished download

## [ ] Task prompt

- Example: My download of orders_2025.csv from the shop's export page kept dropping, and the downloader left its parts folder and state file behind. Can you stitch the parts back into orders_2025.csv and tell me if anything is missing?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on one downloader's own state file and parts folder, with the start-end part names and the retry parts
    - Why bundle: Anyone with an interrupted download in this layout can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any interrupted download of this kind, not just this file
- Reasonable: No
  - Reason: Nobody stitches download parts by hand; a real person re-downloads, and the format is invented for the task
- Why this specific skill: The rules for what a part covers and for a conflict (any disagreement is a conflict) exist only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know the parts layout or the conflict and missing rules, so it would guess a first-wins or last-wins merge

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status, the missing and conflict ranges and the rebuilt file the prompt asks for. The expected answer is computed from the case's own parts by a solver (download.py:task and checks.py:expected, which compares the set of values at every byte), not pasted. It also enforces that the file is written only when complete and that the parts and state file stay unchanged, and the skill's Output format states all of this
- Too vague, what it would miss: Not too vague; it compares the three answer lines exactly and the rebuilt file byte for byte, so a last-wins merge, a missed conflict or a file written for an incomplete download is rejected
- Corner cases: Whitespace inside a line is collapsed but the range list must still use ", " as the skill says, so 100-199,4096-4096 is rejected; the rebuilt file is compared after a utf-8 decode (download.py:solve), which is fine for the csv and log files here

Feedback from human on verifiers:

TBA
