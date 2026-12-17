# [ ] tax-refund-estimate

**Decision: Revise. The need is real and valuable ("will I get a refund?"), but the cases are invented figures typed into the prompt; a real person would hand over their actual tax documents and expect the agent to find every income item there. Rebuild each case on real-form documents (W-2, 1099-INT, 1099-DIV, 1099-B, 1098, in the IRS forms' actual layout) that the agent reads, and fix the earned income tax credit: cases 002, 003 and 008 expect refunds about $1,600, $420 and $375 below the real ones, so either add the credit to the skill and the computation or put its filers out of scope and replace those cases.**

Author: vedant-80 (vjb5)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, personal finance (US federal income tax)

Difficulty: Medium
  - Reason: The agent applies about ten stated rules in order, to the cent: the $3,000 loss limit, standard versus itemized with the $40,000 SALT cap, splitting taxable income into an ordinary part and a preferential part stacked on top for the 0%/15% rates, and the child credit's refundable part. The hard cases are 009 (a short-term gain with a long-term loss, so only the dividends are preferential), 010 (the preferential part straddling the 0% limit) and 002 (credit larger than the tax, so part comes back)

Skill summary: Someone asks before filing whether they will get a 2025 federal refund; it works out adjusted gross income, the deduction, taxable income, tax on the ordinary and preferential parts, the child tax credit and its refundable part, then compares the total tax with withholding; for example, a single filer with $58,400 wages, $212 interest and $6,150 withheld has taxable income $42,862.00, tax $4,904.94 and a refund of $1,245.06

Background (non-technical general description): Before filing, many people want to know whether they will get money back or owe. Federal income tax is computed from income minus a deduction, taxed in brackets, with lower rates on qualified dividends and long-held investments, then reduced by credits such as the child tax credit; the result is compared with what the employer already withheld. The 2025 amounts and the order of the steps are summarized in the skill

## [ ] Task prompt

- Example: Doing my 2025 taxes soon and wondering if I'll get a refund. I'm single, my W-2 says $58,400 in wages and $6,150 federal tax withheld, and I earned $212 of interest on my savings account. That's everything.
- Natural or too structured: Natural
  - Reason: Each prompt states the facts the way a person would (W-2, 1099, "sold some losers", "we're in New Jersey"), with no file and no format request. But 002, 003 and 008 describe low-income workers whose real refund includes the earned income tax credit, which the task's answer leaves out

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any wage earner with simple investment income can use it, and it can work with budgeting or savings skills
- Unique and specific to the task prompt: No
  - Reason: It works for any single, joint or head-of-household return within its stated scope
- Reasonable: Yes, apart from the missing earned income credit
  - Reason: "Will I get a refund?" is a common question; the 2025 figures in the skill (standard deductions, brackets, 0% limits, $2,200 child credit with $1,700 refundable, $40,000 SALT cap) match the 2025 law. The scope list (skill/estimate-federal-tax/SKILL.md:12) sends filers it doesn't cover away, but not those who qualify for the earned income credit
- Why this specific skill: It fixes the 2025 numbers, the stacking of preferential income on top of ordinary income, the order the child credit is used, cent rounding and computing from the brackets instead of the IRS tax table, so there is one exact answer
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: verifiers/tax.py estimate() computes all eight answer lines in integer cents from the facts typed into each verifier from its prompt, and check_answer compares them line by line (whitespace normalized); every line and rule it enforces is in the skill. But for 002, 003 and 008 the exact answer is not the person's real refund (no earned income credit), so the verifier rewards a wrong figure there
- Too vague, what it would miss: Not too vague; all eight lines must match exactly, including standard/itemized and Refund versus Amount owed
- Corner cases: 005 caps a $7,200 loss at $3,000; 006 and 007 itemize, 007 with $46,100 of state and local taxes capped at $40,000; 008 has taxable income zero; 009 has a short-term gain beside a long-term loss, so the gain is ordinary; 010's preferential income crosses the 0% limit. Computing from the brackets differs by a few dollars from the IRS tax table that real returns under $100,000 use, but the skill states this rule. Missing: the earned income credit in 002 (joint, $61,000, three children, about $1,600), 003 (head of household, $47,800, one child, about $420) and 008 (single, $14,200, no children, about $375); 010 is outside it (investment income above $11,950)

Feedback from human on verifiers:

## Updates from student PRs

### PR #92 (vedant-80, vjb5): vjb5: use cases 006-010 for three tasks, and two new tasks (debt-payoff-plan, tax-refund-estimate)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task replacing the author's dropped etf-finder and houston-concerts: env/, skill/estimate-federal-tax/SKILL.md, use-cases/001-010.json (facts in the prompt, no files), verifiers/tax.py and verifier_001-010.py calling estimate() with the prompt's facts in cents. It estimates a 2025 federal refund for single, joint and head-of-household filers: standard or itemized deduction ($40,000 SALT cap), brackets, 0%/15% on qualified dividends and long-term gains, the $3,000 loss limit, and the child tax credit with its refundable part. The skill does not cover the earned income tax credit and does not say so (the PR states this as a known limit): cases 002 (joint, $61,000 wages, three children), 003 (head of household, $47,800, one child) and 008 (single, $14,200, no children) describe filers who would claim it, so EXPECTED there is below the person's real refund. Author's pilot: codex 10/10
- Review points it touches: New task with no staff review yet; every field above is empty. For the Verifier and Task prompt fields: the earned income tax credit gap above (cases 002, 003, 008)
- Your update:

### PR #93 (vedant-80, vjb5): vjb5: dsh-pyrun harness (run_python tool), gpt-oss-120b model, and final report
- Merged: yes (it adds harnesses/dsh-pyrun, a dsh variant with an MCP run_python tool, the model openai/gpt-oss-120b on DeepInfra in benchmark/run.py and benchmark/config.yaml, and reports/vjb5/). Checks on the merged result: uv run ruff check . passes; this task passes check with the case list widened to 001-010, and plain check fails only on the expected 001-005 line
- What changed: no task change beyond PR #92: it carries #92's task commits, identical to what #92 merged
- Review points it touches: none beyond PR #92's; its report (reports/vjb5) names the missing earned income credit too
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 each test a different rule: 001 plain wages and interest, 002 refundable child credit, 003 head of household with a child, 004 dividends and a long-term gain at 15% (owes), 005 the $3,000 loss limit, 006 itemizing, 007 the $40,000 SALT cap, 008 income under the standard deduction, 009 a short-term gain beside a long-term loss, 010 preferential income across the 0% limit (owes). The figures are realistic and the prompts vary in voice, with no template. Weak: 002, 003 and 008, where the expected refund leaves out the earned income credit these filers would get (see below)
- New problems: The skill (skill/estimate-federal-tax/SKILL.md:12) does not cover the earned income tax credit and does not send those filers away, so EXPECTED in verifier_002.py ($5,637.00), verifier_003.py ($2,539.00) and verifier_008.py ($380.00, where the prompt asks "do i get it all back?") is below the real refund, by roughly $1,600, $420 and $375 at the 2025 credit amounts. Fix: either add the credit to the skill and tax.py, or add it to the skill's scope list ("say this estimate doesn't cover their situation") and replace these three cases with filers who don't qualify. `./run.sh check task=tax-refund-estimate` fails only on the expected 001-005 line
- **Suggested decision: revise-needed** — move from new to revise-needed: the verifier is deterministic and every rule it checks is in the skill, but three of ten cases reward a refund the person would not really get, since the earned income credit is missing and not declared out of scope.
