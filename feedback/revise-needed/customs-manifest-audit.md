# [ ] customs-manifest-audit

**Decision: Revise (big). The job is real, but the data and rules are invented: a 4-row tariff table with made-up categories, a made-up "minimum believable price per kg" check, and a made-up customs notice. Rebuild it on real public data: the real US tariff schedule (the Harmonized Tariff Schedule from the US International Trade Commission, a pinned edition), real duty rates, real banned origins and the real small-shipment rule, and drop the invented low-price check, so the answer is what a real customs broker would find**

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, customs duties

Difficulty: TBA
  - Reason: TBA

Skill summary: Before a shipment of imported goods is declared to customs, it checks the list of goods in the shipment line by line against the country's import tax table and its current import rules, flags every problem (a wrong product code, a missing import licence, a price that looks too low, goods from a banned country), and works out the import tax owed

Background (non-technical general description): When a company imports goods, each item in the shipment must be declared to customs with a product code from an international list (wool yarn has one code, cotton fabric another), its price and where it was made. The code decides the import tax. Some goods need an import licence, goods from some countries are banned, and customs gets suspicious when a price is far too low. Customs brokers check the shipment list for these problems before declaring it, to avoid fines and delays. The rules are summarized in the skill

## [ ] Task prompt

- Example: The forwarder just sent the manifest for our next container. Before I file the entry, can you check it against our tariff reference and the trade measures notice that's in force? I need every problem on it and the duty we'll actually owe.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the importer's own manifest, tariff schedule and trade measures notice layouts, which the skill reads as given
    - Why bundle: Any customs broker or importer can use it, and it can work together with other trade-compliance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any shipment manifest audited against a tariff schedule and a measures notice
- Reasonable: No
  - Reason: Brokers do check manifests before filing, but the tariff table, the low-price rule and the customs notice are invented
- Why this specific skill: The four violation tests, the duty rounding and the de minimis rule are defined in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know how undervalued is computed (rate per kg times weight, rounded half up), that refused lines pay no duty, or how de minimis zeroes the total

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flagged lines and the total duty the prompt asks for. The expected answer is computed from the case's own manifest.csv, tariff_schedule.csv and trade_measures.txt by customs.solve with exact fractions, not pasted. The line order, violation order and amount form are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every flagged line and the total exactly, so a missed violation, a wrong order of violations or a duty off by a cent is rejected
- Corner cases: None found in the data; the parser assumes net weights with exactly three decimals and notices worded as in the five cases, which holds for these files. Whitespace inside a line is collapsed, so extra spaces are accepted

Feedback from human on verifiers:

TBA
