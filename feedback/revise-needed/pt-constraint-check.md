# [ ] pt-constraint-check

**Decision: Revise. A real need (an adviser checks a proposal against the client's limits before sending it), but case 002's prompt lists NVTX, ORBL, QNTM, HLXA and PWRG while its verifier uses NVDA, AAPL, MSFT, UNH and XOM, so an agent that follows the prompt is marked wrong; make the two match, with real tickers**

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, portfolio limits

Difficulty: Easy
  - Reason: Each check is a comparison with a limit given in the prompt; the only traps are adding up each industry's weights, a weight exactly at its limit being fine, a negative weight, weights that do not add up to 100%, and an all-cash portfolio

Skill summary: Before sending a client a proposed portfolio, an adviser checks it against the limits agreed with that client, such as at most 25% in any one stock, at most 45% in one industry, at least 5% kept in cash and only the stocks the client allows; it lists every limit the proposal breaks and which stock, industry or cash line breaks it; for example, 27% in Coinbase breaks the 25% cap, Coinbase is not on the allowed list, and 2% cash is under the 5% minimum

Background (non-technical general description): Investment advisers and fund managers agree limits with each client, such as how much may sit in one stock or one industry sector and how much must stay in cash, and they check each proposed portfolio against those limits before trading. A compliance analyst or portfolio manager would need this check done. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Our moderate-risk client's proposed allocation is attached (the CASH row is the cash weight). Their limits: max 25% in any one position, max 45% per sector, at least 5% cash, and they only allow NVDA, AAPL, MSFT, UNH, JNJ, XOM and CVX. Does it comply? List anything it breaks.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any adviser or portfolio manager who checks a proposed allocation against client limits can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any allocation and any set of investor limits, not just this prompt
- Reasonable: Yes
  - Reason: Advisers really check a proposal against a client's limits before sending it
- Why this specific skill: The rule names, what each rule's subject is and the at-the-limit tolerance are fixed by this skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the verdict and every violation line, and the expected lines are computed by the solver in verifiers/rules.py from the limits and holdings, and every format rule it enforces is in the skill's Output format. But use case 002's prompt lists the holdings NVTX, ORBL, QNTM, HLXA and PWRG while verifier_002.py:6 uses NVDA, AAPL, MSFT, UNH and XOM, so it expects a compliant answer where the prompt's own tickers are all outside the allowed list
- Too vague, what it would miss: Not too vague; it compares the verdict line exactly and the set of violation lines exactly, and rejects a missing, extra or repeated line
- Corner cases: Use case 002 as above: an agent that follows the prompt reports five disallowed-ticker violations and is marked wrong. Otherwise at-the-limit values are handled with a 1e-9 tolerance and sums are rounded to 12 decimals, and the empty-holdings case 004 is covered; matching is case-sensitive, so "violation:" or a lower-case subject is rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches a proposal.csv and states the caps, cash minimum and approved list in the prompt (typed into the verifier): 006 a rounded cash balance, 007 a utility replaced by a bank, 008 a hedge, 009 a small residual, 010 five names with a full exception list
- Review points it touches: Decision (Revise: case 002's prompt tickers differ from its verifier's): case 002 is not changed, so the mismatch stays. The new cases use real tickers in both prompt and verifier. Task prompt: five more prompts
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Revise: case 002's prompt tickers (NVTX, ORBL, QNTM, HLXA, PWRG) differ from its verifier's (NVDA, AAPL, MSFT, UNH, XOM) | Still holds: case 002 and verifier_002.py are unchanged by the PRs |
| Task prompt | Natural; limits and allowed list in the prompt, allocation attached or typed | 006-010 attach proposal.csv and state limits in one or two sentences, e.g. 006: "Our custodian rounds the cash balance. Will this pass a 20% name limit, 40% sector ceiling and 20% cash minimum?" Natural in tone, but 006's cash hint is a red herring (cash is exactly 0.20; the odd weight is JNJ 0.1999995) |
| Skills | Six rules (max-position, max-sector, min-cash, disallowed-ticker, negative-weight, weights-sum), at-limit tolerance, Output format | Unchanged (`git diff 5e473e8e4 HEAD` touches no skill file) |
| Verifier | Solver in verifiers/rules.py computes expected lines; exact verdict and violation set | Unchanged solver; verifier_006-010.py call `answer(...)` on `proposal("00N")`, the case's own CSV, with limits typed from the prompt (checked: they match each prompt). No rule beyond the skill |
| Use cases | 001-005 | 001-010. Expected: 006 yes; 007 disallowed+max-position JPM, max-sector Financials, min-cash; 008 disallowed+negative OXY (Energy at limit 0.50); 009 weights-sum only (sum 0.999998); 010 max-sector Tech and Health (NVDA 0.2000000005 at limit). 007 repeats 001's pattern (one off-list name over the cap, its sector over, cash short); 008 repeats 003's negative-weight case; 006 (0.1999995) and 010 (0.2000000005, 0.1799999995) use weights no real proposal carries, written only to probe the tolerances |
| Difficulty | Easy | Still Easy: same comparisons; the new cases add only more at-limit and tolerance probes |

- Open points from the staff review:
  - Case 002 prompt/verifier ticker mismatch: still open. use-cases/002.json lists NVTX, ORBL, QNTM, HLXA, PWRG; verifiers/verifier_002.py:6 still uses NVDA, AAPL, MSFT, UNH, XOM and expects `Compliant: yes`, where the prompt's holdings are all off the allowed list. PR #101's report notes every harness fails case 002.
- New problems:
  - Weak cases: 006 and 010 rely on 7- and 10-decimal weights (files/006/proposal.csv:5, files/010/proposal.csv:2,6) that only test the 1e-6 / 1e-9 tolerances; 007 and 008 are near-repeats of 001 and 003.
  - `./run.sh check task=pt-constraint-check` fails only on the expected 001-005 file-count line.
- **Suggested decision: revise-needed** — the review's blocking issue (case 002's prompt and verifier disagree) is unchanged; fix 002 with real tickers in both, and consider replacing 006/010's artificial decimals with realistic weights.
