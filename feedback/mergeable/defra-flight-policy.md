# [ ] defra-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: Hard
  - Reason: The agent must read a flight search file, keep only flights that land before the traveller's business starts, measure the journey length across time zones, and then apply a long chain of rules where small details, such as a journey of exactly 5 hours, a health letter on file or a manager's approval still awaited, change the decision

Skill summary: When a travel coordinator at Defra, a UK government department, asks which flight to book for a colleague, it reads the flight search results and the department's travel rules and decides whether to book a flight (and which one), hold it until a manager approves, or refuse the trip; for example, a flight under 5 hours must be economy, and business class on a longer flight needs a reason or a manager's approval

Background (non-technical general description): Defra is the UK government department for the environment, food and farming. Like most employers, it has a written travel policy saying which flights staff may book on work trips: which seat class is allowed for how long a flight, when a manager must approve, and what is never paid for, such as personal trips. Whoever books a colleague's flight has to follow it. The rules are summarized in the skill

## [ ] Task prompt

- Example: Grace Adeyemi, our wildlife crime enforcement lead, is off to the wildlife trade enforcement conference in Singapore. She has to be in the room for the opening session at 2pm on Friday 18 December, so she's flying out of Heathrow the day before, the 17th. Economy, and she's asked for the cheapest one that gets her there in time. Gareth Pryce, her line manager, has okayed her flying. Results from the booking tool attached. Which one?
  - Note: The dates are filled in as a run on 11 December 2026 sees them; the use case writes them as placeholders that move with the run day
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only works for travellers of Defra, under the department's own Staff Expense (Travel & Subsistence) Policy
    - Why bundle: All Defra staff and travel coordinators can use it, and it can work together with other booking skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Defra flight booking question
- Reasonable: Yes
  - Reason: Travel coordinators need to decide whether to book, hold or refuse a flight so that it follows the policy and the traveller's needs
- Why this specific skill: Because no general skill knows Defra's class-by-journey-length rules and its sign-off rules
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the policy is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer the prompt asks for. The expected decision is computed by rules.solve from the case's search_results.csv, with the trip facts typed from the prompt into each verifier (the dates follow the run day), not a pasted answer. The decision words and the Offer line are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the decision exactly and the offer must be one the solver accepts, so booking business instead of economy, holding instead of booking or a sold-out or late offer is rejected
- Corner cases: Where a hold is unclear (exactly 5 hours or a connection that straddles 5 hours) the solver accepts both the cheapest business offer and the cheapest economy offer, although the skill says to hold the business one; none of the five cases is of that kind. Offers tied on fare are all accepted, as the skill says. The decision word is case-sensitive, as the skill writes it

Feedback from human on verifiers:

TBA
