# [ ] flight-watch-alerts

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, fare alerts

Difficulty: Medium
  - Reason: The agent walks through the price log keeping track of the last alert; the care is in comparing with the last alert's price, not the previous check's, starting over when the price goes back above the target, and counting the 12 hours across midnight and month ends

Skill summary: A traveller set a price alert on a flight, such as "tell me when Houston to New York drops to $250"; given the price tracker's log of every price it checked, it works out which checks should have sent the traveller an alert under the tracker's rules: the first time the price is at or under the target, and again only if it drops at least 2% more and 12 hours have passed, starting over whenever the price goes back above the target

Background (non-technical general description): Apps such as Google Flights or Hopper let a traveller "watch" a flight and get a message when the price drops to what they want to pay. The app checks the price many times a day, and to avoid flooding the traveller with messages it only alerts again when the price has dropped noticeably further. In this task the traveller's alert settings are: alert again only when the price is at least 2% lower than the last alert and 12 hours have passed

## [ ] Task prompt

- Example: I put a $250 alert on Houston to New York for my December trip. I want to see if the tracker's actually been working: going by its history (attached), which of those checks should have sent me an alert?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who watches a fare with a tracker can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any fare watch export and target price, not just these routes
- Reasonable: Yes
  - Reason: A traveller really would want to check whether the tracker alerted when it should have
- Why this specific skill: It states the alert settings the traveller chose (alert again only 2% under the last alert and 12 hours later, start over when the price goes back above the target), like the settings in a fare-alert app
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the list of alert times the prompt asks for. The expected list comes from a solver in verifiers/ (alerts.py alert_schedule) run on the case's own fare_history.csv with the target from the prompt. The time format and No alerts line it enforces are in the skill's Output format
- Too vague, what it would miss: Not too vague; the answer lines must equal the expected times exactly, so one missed or extra alert fails
- Corner cases: None found; the 2% test uses whole numbers (watch.py via alerts.py decide, price x 100 against last x 98) and 12 hours exactly is enough, as the skill says

Feedback from human on verifiers:

TBA
