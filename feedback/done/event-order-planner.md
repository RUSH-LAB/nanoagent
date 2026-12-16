# [ ] event-order-planner

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, project tasks

Difficulty: Easy
  - Reason: The lists are short (5 to 16 tasks) and any order that respects the prerequisites is accepted; the only care is spotting when no order exists, such as a circle or a task that depends on something not on the list, as in the release checklist whose "Update the docs site" is not one of its items

Skill summary: Given a to-do list where some jobs must wait for others (a wedding, an office move, a kitchen redo, a conference), it gives an order to do them in so every job comes after the jobs it waits for, for example set the date, then book the venue, then the guest list, then send the invitations; or it says that no order works because the list goes in a circle or a job waits for something not on the list

Background (non-technical general description): Project plans, event checklists and task trackers often list tasks that can start only after others are finished. Planners, such as an event organizer, turn that list into a workable order, and they need to notice when the requirements contradict each other and no order is possible

## [ ] Task prompt

- Example: I exported our conference planning board, it's attached. Can you put the tasks in an order we can actually work through, so nothing gets started before the things it depends on?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a task list can use it, and it can work together with other planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any list of tasks with prerequisites
- Reasonable: Yes
  - Reason: People plan weddings, moves and launches and need an order that respects dependencies
- Why this specific skill: The skill says what to do with a missing prerequisite or a circle, which a person would not guess
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the agent says whether an order exists and, if so, that the order is valid. The expected answer is computed from the case's file or told tasks by checks.py and ordering.py, not pasted. Any valid order is accepted, as the skill says. The numbered line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it needs every task exactly once, after all its prerequisites, and the right possible or impossible
- Corner cases: In the told cases a task must be named as the message names it (setting the date), so a shortened name like Set the date is rejected as unknown. A trailing full stop on a task line is also rejected. Capitalization and extra spaces are ignored

Feedback from human on verifiers:

TBA
