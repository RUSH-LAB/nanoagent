# [ ] njc-cabin-meal-allowance

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (apply an organization's travel rules), under the Government of Canada's NJC Travel Directive, which njc-v328-flight-policy in the same group also uses; this one adds the meal and incidental allowance, which the merged task can include. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, government travel allowances

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out which cabin a public servant may fly in on each outbound leg and how much meal and incidental allowance they get for a trip under the National Joint Council travel rules

Background (non-technical general description): The National Joint Council (NJC) is the body in which the Government of Canada and its public-service unions agree on common workplace terms, including the Travel Directive that sets the rules for employees travelling on government business. The directive covers things like which flight class a traveller may use and the daily allowance for meals and incidentals. The people who need this are travellers and the administrators who approve and process their trips. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Keiko Sato is off to Tokyo for the trade talks and wants to know her cabin before I book anything. She thinks that because Sakura Pacific has no business class on the Toronto to Tokyo leg she's stuck in economy all the way, and she asked whether we could just put her in business on another airline instead. She also wants the dinner allowance on the 14th even though the reception that night is a full dinner. Itinerary attached. She's in a hotel, in travel status from 7:00 on April 12 until 18:30 on April 15, and gets dinner on the flight out on the 12th, breakfast and lunch on the 13th, the reception dinner on the 14th and dinner on the 15th. What cabin does each leg get, and what are her meal and incidental allowances?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only applies to public servants under the NJC Travel Directive and uses its rates.csv
    - Why bundle: Anyone who plans NJC travel can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any NJC trip, not just this prompt
- Reasonable: Yes
  - Reason: Travellers and travel staff do need the cabin and allowance a trip entitles them to
- Why this specific skill: The 540 minute rule, the module split and the meal clock times are defined only in the skill
- Could other common skills do it: No
  - Reason: The directive and its rates exist only in the skill, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cabins, longest block and allowances the prompt asks for. The expected lines are computed by oracle() in verifiers/njc.py from each case's itinerary.csv and the skill's rates.csv, with the trip facts typed in from the prompt. Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every cabin, the block minutes, the currency and the three amounts exactly
- Corner cases: None found; a status that ends exactly at a meal time counts that meal, as the skill says

Feedback from human on verifiers:

TBA
