# [ ] context-trimmer

**Decision: Drop. The trimming rule and the log format are invented for one made-up support bot, so only its own engineers would ask, and applying the rule is a general coding exercise any model can do without the skill**

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, chatbot sessions

Skill summary: A company's customer-support chatbot can only remember a limited amount of a conversation; given a saved chat and that limit, it follows the company's own made-up rule for which old messages the bot forgets first, and reports which messages are kept and which are forgotten

Background (non-technical general description): A chatbot can only look at a limited amount of the conversation at once. When a chat gets too long, the program around the bot has to forget some older messages, following a rule its engineers wrote, for example "forget tool outputs first, then the oldest messages, but never the instructions or the customer's last question". Every company writes its own rule; the one in this task is made up

## [ ] Task prompt

- Example: Our support bot's session from this morning went over its 1,500-token history budget. Which messages does the trimming policy drop? The session log is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It applies one support bot's own trimming policy to its own log format, with its own protected messages and two passes
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any session log of this bot and any budget
- Reasonable: No
  - Reason: The trimming rule is made up for one bot, so only its own engineers would ask, and they would run their own code
- Why this specific skill: The result depends on the policy's order of eviction, which only the skill has
- Could other common skills do it: No
  - Reason: Other skills do not know the policy, so they would not evict in the same order or protect the same messages

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status, total, kept and evicted lists the prompt asks for. The expected answer is computed by trim in rules.py from the token counts in each log, with the budget typed from the prompt. The three lines per session are stated in the skill
- Too vague, what it would miss: Not too vague; the status, the total and the order of the evicted ids are compared exactly
- Corner cases: None found; the case exactly at the budget (004) gives unchanged, and the rule that a call takes its result is never reached in rules.py because all results go first

Feedback from human on verifiers:

TBA
