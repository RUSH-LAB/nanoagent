# [ ] sz-event-session-groups

**Decision: Drop. Analytics tools (Google Analytics, Mixpanel, Amplitude) already group events into sessions, and the export comes from such a dashboard; splitting each user's events wherever the gap exceeds the timeout is a basic coding exercise any model writes without the skill, on made-up event logs**

Author: Shitian Zhao (zhaoshitian)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, web analytics

Skill summary: It splits each user's analytics events into sessions using an inactivity timeout

Background (non-technical general description): Web and app analytics tools group a user's activity into sessions, where a long enough gap of inactivity ends one session and starts another. Analysts apply this rule to raw event logs to count sessions and see how people use a product

## [ ] Task prompt

- Example: Our mobile analytics export from Tuesday morning is attached. Can you group each user's events into sessions? A session ends after 30 minutes with no activity.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this analytics export (event id, user, time, event name) and its same-minute tie-break by event id
    - Why bundle: Any analyst with an events export can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any events export and any timeout
- Reasonable: No
  - Reason: Analytics tools already do it; a basic coding exercise
- Why this specific skill: It states that the timeout is measured from the previous event and that a gap equal to the timeout joins
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the sessions the prompt asks for. The expected sessions are computed from the case's events.csv by a solver (sessions.py solve) using the timeout in the prompt. The line format is in the skill and the lines may come in any order
- Too vague, what it would miss: Not too vague; each session's user and event ids in order must match, and the number of lines must match
- Corner cases: Same-minute events are sorted by event id as text, which equals numeric order here because every id has 8 characters. Times are read as YYYY-MM-DD HH:MM, so an export with seconds would crash the solver

Feedback from human on verifiers:

TBA
