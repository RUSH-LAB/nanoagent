# [ ] tonylexfi-evidence-audit

**Decision: Mergeable into pc-evidence-audit, which is kept in [technical/pc-evidence-audit.md](../../appendix/stale/feedback/technical/pc-evidence-audit.md). Same job (check that each quoted piece of evidence really appears on the page it cites), here a draft article's footnotes checked against saved copies of the linked pages; as written the pages come as a developer tool's capture log (status codes, redirect links) and the check is exact string matching. The author gets credit**

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, newsroom fact-checking

Difficulty: TBA
  - Reason: TBA

Skill summary: It checks each footnote in a draft article against the archived copies of the pages it cites, and reports which footnotes hold up and what is wrong with the others

Background (non-technical general description): News articles back up their claims with footnotes that cite web pages, and fact-checkers and editors need to confirm that each cited page really says what the article claims. Newsrooms use web archiving tools to keep a saved copy of each cited page, since live pages can change or disappear. This job checks the draft's quotes against those saved copies

## [ ] Task prompt

- Example: I'm fact-checking our budget story before it runs tonight. The draft is attached, and so is the archiver's capture log for every link in its footnotes. Which footnotes actually check out against what we captured, and what's wrong with the others?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the newsroom archiver's capture log format and a footnote layout of link, dash and quoted passage
    - Why bundle: Any editor or fact-checker can use it, and it can work together with other editing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any draft and capture log in this format
- Reasonable: Yes
  - Reason: Editors do check that quotes match what was captured before publishing
- Why this specific skill: The verdict depends on the first-applies order of six checks and on exact comparison with nothing normalized
- Could other common skills do it: No
  - Reason: The run has no internet access and the verdict names and the capture log meaning exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each footnote's verdict as the prompt asks. The expected verdicts are computed by rules.expected from the parsed draft and capture log of the case, with exact string comparison. The verdict words are stated in the skill, but the check is looser than the skill
- Too vague, what it would miss: It is too loose in two ways: it sorts the lines before comparing (evidence.py:56), so footnotes listed in the wrong order are accepted, and it ignores case, so http error would pass. Each verdict itself is exact
- Corner cases: The draft and the log are read with splitlines, which also splits at U+2028 or U+0085 inside a quote or page text, and footnote lines that do not match the exact link, dash, quote pattern are silently dropped. None of the five cases has either

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: yes, with the conflict resolved by keeping the staff deletion of tasks/catalog-every-source (its files from the PR were removed); benchmark/config.yaml and run.py keep both openai/gpt-oss-120b and the PR's qwen/qwen3.7-flash, and harnesses/claude-onepass and reports/am555/, reports/fs72/ are in. Checks on the merged result: uv run ruff check . passes; ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task), and check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json added, each with a draft .md and a captures.jsonl, verifiers/verifier_006-010.py added, each computing EXPECTED with evidence.solve from the case's files. Expected verdicts include verified, not verbatim, no capture, redirected, HTTP error and no quote (009). Skill and evidence.py unchanged
- Review points it touches: Decision (mergeable into pc-evidence-audit): the PR adds cases only; it does not address the merge. Verifier, Too vague: the sorted comparison and case-insensitive match the review flags are unchanged (evidence.py not edited). Task prompt: five more prompts (newsletter, harbor dredging, dining hall, rent burden, school bond)
- Your update:

### PR #77 (tonylexfi, am555): tonylexfi tasks: use cases 006–010 for five tasks (am555)

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py): a non-breaking space, links differing by a fragment or percent-encoding, a redirect with no quote and a 404 behind a redirect, quotes across line breaks, an en dash for a hyphen, a 206 status, an empty capture; skill and solver unchanged
- Review points it touches: Task prompt: five more examples (newsletter, dredging story, campus paper, rent investigation, school bond story), each with a draft and captures.jsonl. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases. Decision (mergeable into pc-evidence-audit): unchanged by this PR; the pages still come as a capture log. Difficulty: PR reports Codex 10/10 right, 4.9 mean tool calls
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into pc-evidence-audit (same quote-against-cited-page job) | Still holds: PRs #77/#83 only added cases 006-010 (`git diff 5e473e8e4 HEAD` is 172 insertions, all new cases); `tasks/pc-evidence-audit` still exists and the job is the same |
| Task prompt | "I'm fact-checking our budget story before it runs tonight..." Natural | Natural: "Tomorrow's newsletter leads with the bus network feature and I'd like a last look at the sourcing before it goes out to 40,000 subscribers." (006). 010 ("A reader emailed the corrections desk...") is short and real; none of the five names its trap |
| Skills | `audit-footnotes`: footnote/capture-log format, six first-applies checks, exact comparison | Unchanged |
| Verifier | `evidence.solve` + student `rules.expected` on the case's own files; sorted, case-insensitive compare | Unchanged; each `verifier_006-010.py` computes `EXPECTED = solve(case, draft, captures.jsonl)` from its own files. No rule beyond the skill: NBSP, fragment, percent-encoding, en dash, 206 and empty text all fall under the skill's "compare exactly" and "status other than 200" |
| Use cases | 001-005 | 001-010, different in substance: 006 five verified plus one NBSP in the captured text (fn6); 007 a `#depth` fragment and a percent-encoded link (no capture), redirect with no quote (fn3, redirected wins), 404 behind a redirect (fn4, HTTP error wins); 008 quotes across a captured line break (fn2, fn3) and an en dash (fn4), curly apostrophe that does match (fn5); 009 14 footnotes with unused captures, an en dash `52–47` vs `52-47` (fn11), a quote on the wrong page (fn13), 503 (fn14); 010 status 206 and an empty capture. Weak: 006 rests on one invisible character, otherwise all verified |
| Difficulty | TBA | Easy-Medium: rules are mechanical, the traps are invisible characters and check order; PR #77 reports Codex 10/10 |

- Open points from the staff review: sorted, case-insensitive answer comparison (`verifiers/evidence.py:51`) — still open, `evidence.py` unchanged. `splitlines` on draft and log (`evidence.py:24,30`) and silent drop of footnote lines not matching `FOOTNOTE` (`evidence.py:19,25`) — still open; no new case has U+2028/U+0085 or a malformed footnote line. The merge into pc-evidence-audit — not addressed by the PRs.
- New problems: none. Expected verdicts recomputed with `solve` for 006-010 and match the traps above (e.g. 007: verified, no capture, redirected, HTTP error, no capture, verified). `./run.sh check task=tonylexfi-evidence-audit` reports only the expected "must hold exactly 001.json ... 005.json" problem.
- **Suggested decision: mergeable** — The PRs add five sound cases but leave the task's job identical to pc-evidence-audit, which is what the decision rested on.
