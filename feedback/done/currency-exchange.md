# [ ] currency-exchange

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, currency conversion

Difficulty: Medium
  - Reason: The agent downloads the European Central Bank's rate history, finds the right day (the day before when the bank published nothing, such as a weekend or Christmas), and does one multiplication and division with careful rounding; the care is in picking the day and in saying "No rate" for the rouble after the bank stopped publishing it

Skill summary: It works out what an amount of money in one currency was worth in another on a past day, using the official daily exchange rates of the European Central Bank; on a day the bank published no rates, such as a weekend or Christmas, it uses the bank's last rates before that day, and when the bank had no rate for a currency (it stopped publishing the Russian rouble in 2022) it says so instead of guessing

Background (non-technical general description): Exchange rates change every day. When someone needs to know what a past payment was worth in another currency, for taxes, an expense claim, an audit or a travel blog, they often use the official rates the European Central Bank publishes each working day, which accountants and employers in Europe accept. The bank publishes nothing on weekends and holidays, so for those days the usual rule is to take its last rates before

## [ ] Task prompt

- Example: I'm finally writing up the costs of my Japan trip for my blog. I changed 1000 US dollars into yen on March 14, 2015. How many yen was that worth at the ECB reference rate?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who needs an amount in another currency on a past date can use it, and it works together with accounting or travel-expense skills
- Unique and specific to the task prompt: No
  - Reason: It works for any past-date conversion at the ECB reference rates, not just these five prompts
- Reasonable: Yes
  - Reason: People restate invoices, pay and trip costs at the ECB rate of a given day, for accountants, auditors and expense claims
- Why this specific skill: It tells the agent where the bank publishes its full rate history and fixes the usual conventions: the last rates before a day with none, no conversion when a currency has no rate, and rounding to the cent
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the Rate date and Converted lines the prompt asks for. The expected answer is computed from the case's amount, currencies and date by checks.expected over the ECB rates saved in ecb.py, not pasted. The two-decimal form, no thousands separator and the No rate line are all stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the rate day and the converted amount exactly, so a wrong day or a rounding error is rejected
- Corner cases: Lines are only stripped in rates.py, so a doubled space inside a line is rejected although the skill does not say spacing matters; the rates are a saved copy of the ECB history, so a later ECB revision of an old rate would make a right live answer fail. Weekend, holiday and RUB-after-suspension cases are handled by checks.expected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #111 (aw153-rice, zf28): PI-Repl Task and Test Case Additions (aw153 and zf28)
- Merged: no: the PR breaks README.md's rule that starting files and prompts are real or realistic, never filler made for the task, and fixing it would mean rewriting the student's work: citation-field-mismatch's files/006/references.txt holds '2. Nobody AB. A paper that was never published anywhere. Not A Journal. 1999;1(1):1-2. doi:10.1234/comp580-not-a-real-paper' (it names the course), pubmed-full-text-available 006 asks about 'PMID 99999999, PMID 1234567 … One of those numbers may be a typo', and refill-too-soon's cases are 2-5 row logs each built for one rule with a sentence pointing at it. citation-field-mismatch is also the job of citations-not-on-pubmed (same author, the same DOI/ecitmatch lookup). The PR is decided whole, so this task's changes are not merged either. The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: verifiers/ecb.py gains CAD, EEK, HUF, ISK, KRW, NOK, PLN rates (001-005 answers unchanged); use-cases/006-010.json (010 with an .eml hotel bill) and verifiers/verifier_006-010.py added. 006 NOK to PLN; 007 ISK in 2012; 008 KRW to CAD; 009 Estonian kroons on 1 January 2011; 010 a Budapest bill to GBP on the checkout date
- Review points it touches: Verifier: the rate table holds more currencies. Corner cases: 004 and 007 both answer 'No rate' for a suspended currency. Task prompt: five more prompts
- Your update:
