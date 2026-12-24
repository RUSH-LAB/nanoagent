# [ ] traffic-light-schedule-evaluator

**Decision: Drop. No one would ask an LLM this: a driver cannot type a signal plan and arrival times while driving, and traffic engineers do signal delay studies with dedicated software and real detector data; the work itself is clock arithmetic (time since the first green, divided by the cycle) any model does without the skill, and the key rule (yellow always stops) is the author's own convention**

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, traffic signals

Skill summary: It works out, for each vehicle or pedestrian arriving at a fixed-time traffic signal, which light they met, the earliest moment they could cross, and how long they waited

Background (non-technical general description): Many urban intersections use fixed-time traffic signals, which cycle through green, yellow and red on a set schedule regardless of traffic. Traffic engineers and planners use such timing plans to work out how long drivers or pedestrians wait when they arrive at a given moment

## [ ] Task prompt

- Example: I'm checking the signal timing on our corridor, and a colleague and I logged arrivals at two lights this morning, numbering cars between us. Main & 3rd goes green at 7:00:00 and runs 20 seconds green, 5 yellow, 15 red. Oak & 9th goes green at 7:00:07 with 10 green, 3 yellow, 7 red. My log at Main & 3rd: car 1 at 7:00:00, car 3 at 7:00:25, car 5 at 7:00:40, car 7 at 7:01:00, car 9 at 7:01:19 and car 11 at 7:01:20. Hers at Oak & 9th: car 2 at 7:00:17, car 4 at 7:00:07, car 6 at 7:00:26, car 8 at 7:00:37, car 10 at 7:00:47 and car 12 at 7:00:20. For each car, what light did it hit and when could it actually go?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this study's own convention that yellow stops like red, and its own file formats for signal timings and arrival logs
    - Why bundle: Anyone studying signal delay can use it, and it can work together with other transport skills
- Unique and specific to the task prompt: No
  - Reason: It works for any fixed-time signal and any list of arrivals
- Reasonable: No
  - Reason: No one would prompt an LLM like this; drivers cannot, and engineers use dedicated software
- Why this specific skill: Treating yellow as a stop and flooring the cycle position before the first green are rules of this study
- Could other common skills do it: No
  - Reason: A general agent would likely let an arrival on yellow cross, and the skill is the only place that says yellow stops

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the light, crossing time and wait the prompt asks for. The expected lines come from the evaluate_arrival solver in verifiers/rules.py run on the CSV files (case 002) or on the values typed in from the prompt (001, 003, 004, 005). The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares each line's light, crossing time and wait, and the number of lines
- Corner cases: In case 001 the expected order is the order the prompt lists them (all Main & 3rd, then all Oak & 9th, verifier_001.py:7-20), so a reply in car-number order would be rejected, though the prompt just says each car. The skill does say to keep the order given. Leading zeros in the hour and upper case are accepted (crossings.py:56-68)

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #98 (raghavbollam, rrb6): Raghav Reddy Bollam (rrb6) - task submissions
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json, files/006-009/ (gate_timings.csv, night_shift.csv, shuttle_plans.csv with stop_line_log.csv, dispatch_log.csv; 010 has data in the prompt only) and verifiers/verifier_006-010.py added, each using the task's shared solver; skill, solver and cases 001-005 unchanged. 006 three riders at three gates with offset plans at one clock time; 007 a first green noted at 00:03:41 while the light cycled since midnight (work backwards); 008 several stop-line observations per bus, kept in GPS order; 009 carts arriving at the same second once a minute; 010 groups at the yellow/red boundary
- Review points it touches: Decision: the task stays dropped (unreasonable/); the PR adds cases and does not change the job, so the drop reason (no one would ask an LLM this; clock arithmetic any model does; yellow-always-stops is the author's own convention) is not addressed. Task prompt: five more prompts; 006 has a hint sentence ('The observers wrote down three different colors')
- Your update:
