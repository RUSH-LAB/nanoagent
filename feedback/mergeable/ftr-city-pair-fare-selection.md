# [ ] ftr-city-pair-fare-selection

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (pick the work flight an employer's travel rules allow, from the fares on file), here under the US government's public rules (the GSA City Pair fares and the Federal Travel Regulation), plus the trip's meal money; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, federal travel pricing

Difficulty: TBA
  - Reason: TBA

Skill summary: For a US federal employee's work trip, it picks the flight fare the government's rules require (the discounted fare the government agreed with an airline for that pair of cities, in the right seat class, or a cheaper public fare only when it really saves money) and works out how much meal money the traveller gets for the trip

Background (non-technical general description): The US government agrees discounted airline fares between pairs of cities each year (the "City Pair Program"), and federal employees on work trips must normally use them. A public rulebook, the Federal Travel Regulation, also sets which seat class is allowed and how much daily meal money a traveller gets, with less on the first and last day. Government travel offices price every official trip this way. The rules are summarized in the skill

## [ ] Task prompt

- Example: Samuel Okoro just replied on the Denver authorization thread:

  "It's the aquifer panel in Denver, most of the week. Sagebrush Air has a $96 public fare, but its late arrival adds about twenty dollars of extra costs, so the difference is a wash and I'd rather just fly United, the contract carrier."

  Before I approve it, what should we actually book, and what's his M&IE? His TA and GSA's City Pair awards file are in the folder.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the GSA City Pair awards file layout and the travel authorization the travel system prints
    - Why bundle: Anyone who prices federal travel can use it, and it can work together with other travel and expense skills
- Unique and specific to the task prompt: No
  - Reason: It works for any federal trip with a travel authorization and an awards file
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It applies the City Pair and Federal Travel Regulation rules to the authorization's facts, such as the cabin ceiling and the M&IE tiers
- Could other common skills do it: No
  - Reason: The awards are in the attached file but the thresholds and the way to pick the fare and M&IE are only in the skill, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the fare and M&IE the prompt asks for. The expected answer comes from a solver in verifiers/ (rules.py oracle) run on the case's travel_authorization.txt and awards file. Every line of the answer block, with its amount format, is in the skill's Output format
- Too vague, what it would miss: Not too vague; all six lines must match exactly, including the carrier, fare type, fare, cabin ceiling and M&IE to the cent
- Corner cases: None found; whitespace is collapsed (fares.py answer_lines) but case and decimals must match, which the skill states

Feedback from human on verifiers:

TBA
