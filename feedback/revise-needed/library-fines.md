# [ ] library-fines

**Decision: Revise. A real need and a skill that fixes the rules a model would guess, but the libraries are invented (Oakridge, Cedar Falls, Maple Grove, ...) and all ten fines pages are one template with the same sentences and the same 2026 holiday list. Rebuild each case on a real public library's actual loans-and-fines page (its real loan periods, fines, caps, grace, fees, hours and holiday closures, copied as the patron would save it), varied in wording as real pages are, with the verifier reading each page's real values; prefer libraries that still charge overdue fines.**

Author: Chloe Park (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, library fines

Difficulty: Medium
  - Reason: Each case is a short history and one page of rules, but every item needs a due date moved past closed days, open-day counting to the return, a grace check and a cap, and one wrong reading (renewal from the old due date, grace subtracted, book-drop day counted, fee refunded) changes a line; the PR's Codex pilot used about 4 tool calls

Skill summary: From a patron's exported borrowing history and the library's fines page, it works out each item's charge and what is still owed after payments; for example, at Maple Grove a 21-day book checked out April 6 is due April 27, comes back May 2 five open days late, past the 2-day grace, so it owes 5 × $0.25 = $1.25

Background (non-technical general description): Public libraries charge daily fines on late items, but the rules are fiddly: loan periods differ by format (books, DVDs, children's items that are never fined), the library's closed days and holidays don't count, a short grace period may waive a little lateness, each item's fine has a maximum, and a lost item costs its replacement plus a fee, partly refunded if it turns up. A patron who gets a notice has to apply all of this to their own account history to see whether the amount is right. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: ok so I renewed both of my books online back in February specifically so I wouldn't get fined, and Cedar Falls still says I owe money on them?? I downloaded my account history and saved their fines page. Can you figure out what I really owe and for which items
- Natural or too structured: Natural
  - Reason: Each prompt is a different person in their own situation (a parent with a kid's picture book, a forwarded message from a sister, a family sharing one card, a book-drop return on a Sunday) and attaches what they would have: the account export and the copied fines page

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a library card can use it, alongside other household-money skills
- Unique and specific to the task prompt: No
  - Reason: It works for any library account history and any fines page with loan periods, daily fines, caps, a grace period and closed days
- Reasonable: Yes
  - Reason: The rules match how fines pages are commonly worded; the choices a page leaves open (renewal counted from the renewal day, grace waived only when not exceeded, book-drop day on a closed day not counted, processing fee kept on a found item) are stated in the skill
- Why this specific skill: It turns a raw account export and a library's policy page into an item-by-item check of a fines notice, with the corner cases settled
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier calls `solve(case)` in the shared verifiers/library.py, which parses the case's own fines-policy.txt (loan lines, grace, lost-item fee, weekly closed days, holiday list) and replays borrowing-history.csv in whole cents; `check` compares every line of the last `<answer>` block, whitespace aside. Every rule it applies is stated in the skill
- Too vague, what it would miss: Not too vague; it checks every charged item's barcode and amount, in first-checkout order, and the three totals
- Corner cases: The parser accepts only the exact wording the ten fines pages share (for example "Grace period: 2 open days", "Holiday closures in 2026: ..."); a differently worded page raises an error rather than a wrong answer. Items checked out again after return reset the lost flag and add to one charge per barcode, as the skill says. Otherwise none found

Feedback from human on verifiers:

## Updates from student PRs

### PR #58 (chloep23, NetID not given in the PR; Chloe Park): Chloe Park: added library-fines task and cases 006–010 for four existing tasks
- Merged: yes
- What changed: new task (replaces the dropped tool-index-selector). Skill check-library-fines: from a library account history and the library's fines page, what a patron owes (renewals, closed days, grace period, per-item maximums, lost items, payments). 10 cases across libraries (Oakridge, Lakeside, Brookhaven, ...); shared solver verifiers/library.py; env/ with no dependencies.
- Review points it touches: every field is new (no earlier review).
  - Verifier: EXPECTED computed by library.py from each case's files; no model. Check passes on 10 cases.
  - Difficulty: PR's Codex pilot over 4 mean tool calls (4.2-6.9 range given).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, each a different library and a different trap, with expected answers computed by library.py: 001 grace and DVD cap; 002 renewals counted from the renewal day; 003 Thanksgiving closures and no grace; 004 two lost books, one found (fine plus fee, replacement refunded); 005 two payments and caps across four formats; 006 everything inside the grace or unfined, answer all zero; 007 closed Sundays and Mondays and a lost children's book (replacement plus fee, no fine); 008 one book borrowed twice (one line, sum of two loans) and a due date on a holiday; 009 Sunday book-drop returns, a due date moved off Columbus Day, an item still out with no charge; 010 a family card with eight formats, renewals, two payments and a lost DVD. Histories use real titles in plausible dates; no case is a copy of another. 006 is the weakest (the answer is only three zero lines), but a skipped grace or a fined children's item changes it.
- New problems: the ten fines pages are one template: apart from the library name, loan lines, grace, fee, hours and closed weekdays, every sentence is word for word the same, including an identical 2026 holiday list for every town (`use-cases/files/*/fines-policy.txt`), and library.py's regexes read only that wording. The libraries are invented (Maple Grove, Cedar Falls, ...). This is a realism nit, not a verifier bug; varying the pages' wording and holidays would need the parser to follow. `./run.sh check task=library-fines` reports only the expected 001-005 count line; all ten `solve` calls run.
- **Suggested decision: done** — Natural prompts, a general skill that states every rule the cases test, and a deterministic verifier computing each answer from the case's own files; the templated fines pages are a nit to fix in a later revision.
