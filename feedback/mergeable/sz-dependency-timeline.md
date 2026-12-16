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

## Updates from student PRs

### PR #105 (haotianxia, sz128): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: skill/plan-timeline/SKILL.md: a new paragraph on reading the plan from planning-export CSVs (Task, Duration, Predecessors separated by ';', a Not Before time from plan start), a step starting at the latest of time 0, its predecessors' finishes and its not-before time, and the output naming steps as the export does; rule 3 shortened. verifiers/timeline.py: new solve_exports and named_steps; verifiers/operation.py: a step's finish now adds max(ready, getattr(job, 'not_before', 0)) (jobs from the JSON plans of 001-005 have no not_before). EXPECTED of 001-005 unchanged. Cases 006-010 added: two or three exports read as one plan, a step waiting on a step in another export, a not-before time, an updated duration, a milestone with no length, a closing job on its own branch that sets the end
- Review points it touches: Skills: the skill now also reads CSV planning exports and a not-before time. Verifier: the solver gains the export reader and not-before; the getattr default of 0 covers jobs that have no not_before field. Task prompt: five more prompts in one shape (2-3 sheets, three named steps' start and finish, the total, and in four of five 'X is now N days'); the exports have integer Duration and Not Before columns, where tools such as MS Project export dates and row-number predecessors
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into event-order-planner (same plan-with-waits job, here with durations); replace the CI pipeline case with an everyday plan | Still holds: the core job is unchanged; the PR adds CSV exports and not-before holds, which widen the input form, not the job. Case 002 is still the CI pipeline (`use-cases/002.json:2`) |
| Task prompt | Natural: the kitchen redo told in prose | 006: "Can you sanity check the turnover dates for the Riverside clinic fit-out? I've attached the site programme and the controls contractor's export. Controls Checkout is now eight working days..." Natural each, but all five follow one shape: attached sheets, three named steps' start and finish, the total, and in four of five "X is now N days" |
| Skills | Bundle skill: start at the latest finish of direct waits, zero-length steps, total = latest finish, fixed answer format | Adds a paragraph on reading CSV exports (Task, Duration, `;`-separated Predecessors, Not Before from plan start, updated estimates) and folds not-before into rule 4; output must use the export's task names (`skill/plan-timeline/SKILL.md:10,17,25`) |
| Verifier | Solver computes times from steps typed into each verifier; only the numbers on each line are compared, names never read | 006-010 compute from the case's own CSVs (`verifiers/timeline.py:41-55`) with the prompt's updated duration typed in, and compare whole lines with names, case and spaces folded (`named_steps=True`, `timeline.py:78-80`). No rule beyond the skill. Computed: 006 totals 26, 007 23, 008 22, 009 17, 010 25 |
| Use cases | 001-005 | 001-010. 006-010 differ from 001-005 in substance (exports split across 2-3 files, cross-file waits, binding not-before holds, milestones, a post-handover step that sets the total in 006 and 010) and from each other in domain (clinic fit-out, gallery, library move, conference, aviary). Data are invented but realistic; the CSVs share one template. Weakest: 008, the only one without an updated estimate, otherwise the same pattern |
| Difficulty | TBA | Medium for 006-010: cross-file waits, holds that bind (006 Fire Doors held to 16 after Wall Close finishes 14) and a total set by a step after the asked milestone; 001-005 stay easy |

- Open points from the staff review: names not checked, "Drywall" with Cabinets' numbers passes: fixed for 006-010 only (`verifiers/verifier_006.py:13` etc. pass `named_steps=True`); still open for 001-005, which call `check_answer(run, EXPECTED)` and compare numbers only (`verifiers/verifier_001.py:24`, `timeline.py:65-71`). Text before "start" and a trailing full stop: still accepted in 001-005 (`timeline.py:67`); in 006-010 a trailing full stop now fails. CI pipeline case to replace with an everyday plan: still open (`use-cases/002.json`).
- New problems: the two checks disagree on the same format: 001-005 accept wrong names, 006-010 reject a trailing full stop or units, so one task grades the same reply format two ways. `use-cases/files/008/moving-company.csv:10` (`Box Collections,4,`) has one field fewer than its header; csv.DictReader reads Not Before as None and the verifier treats it as 0, so the answer is right, but the row is malformed. The exports give Duration and Not Before as plain integers and predecessors by name, where real tools (MS Project, Smartsheet) export dates and row numbers, as the PR section notes. `./run.sh check task=sz-dependency-timeline` fails only on the 001-005 count line.
- **Suggested decision: mergeable** — The job is still event-order-planner's with durations; the new cases are code-computed from their own files and add real substance (exports, holds), so they are worth carrying into the merged task, with 001-005 switched to the named-line check and the CI case replaced.
