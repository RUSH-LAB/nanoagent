# [ ] sz-dependency-timeline

**Decision: Mergeable into event-order-planner, which is kept. Same job (a plan whose steps wait for other steps: a kitchen redo, a wedding, a move), here with how long each step takes, so it gives each step's start and finish and how long the whole plan takes, not only the order; the CI pipeline case is developer work and should be replaced by an everyday plan. The author gets credit**

Author: Shitian Zhao (zhaoshitian)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, project planning

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out when each step of a plan can start and finish, and how long the whole plan takes, from how long each step lasts and what it has to wait for

Background (non-technical general description): Project planning often involves steps that cannot start until other steps finish, whether in building, cooking or software work. Planners work out the earliest each step can start and finish and how long the whole plan takes, a technique related to the critical path method used in project management

## [ ] Task prompt

- Example: We're redoing our kitchen and I'm trying to get a handle on the calendar. Demo starts today and takes 3 days. After demo, the plumbing rough-in takes 2 days and the electrical rough-in takes 3, and different crews can do them at the same time. The inspection takes a day once both rough-ins are done. Then drywall, 4 days, then cabinets, 2 days. Once the cabinets are in, the countertop people come and template, which is a day, then fabrication takes 8 days and the install is one more day. Oh, and we ordered the appliances today and the store says delivery takes 25 days. Installing them is a day, after the countertops are in and the appliances have arrived. Counting today as day 0, when does the drywall start and finish, when do the appliances go in, and how many days until the whole kitchen is done?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone planning a project, a run or a dinner can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any plan with steps and waits
- Reasonable: Yes
  - Reason: People do plan timelines from steps and waits
- Why this specific skill: It states the start-at-the-latest-finish rule and the zero-length step as the person means them
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: The expected times are computed from the steps typed into each verifier from the prompt, by a solver (operation.py expected), and the format is in the skill. But the check compares only the numbers on each line, not the step names (timeline.py numbers())
- Too vague, what it would miss: It would accept the right numbers under wrong step names, such as "Drywall: start 11, finish 13" with the numbers of Cabinets. It also accepts text before "start" on a line
- Corner cases: A trailing full stop is accepted ("Total: 20."). Lines with the names swapped but the same numbers pass. Names are never read, so a missing or misspelled name passes

Feedback from human on verifiers:

TBA
