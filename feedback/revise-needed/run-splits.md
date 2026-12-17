# [ ] run-splits

**Decision: Revise. The situation is real (a watch dies mid-run, files to merge, splits wanted), but the GPS tracks are generated, not real runs (the Chicago Marathon runs over Lake Michigan; the parkrun is far from its park). Rebuild every case on real data: real GPX exports from a real app or watch (Garmin, Strava, Coros, Apple Watch through an exporter) of real routes, in each app's actual GPX form, with the verifier reading them.**

Author: Runhua Liu (XcutingUnicorn235, rl218)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, running GPS tracks

Difficulty: Medium
  - Reason: One short stdlib script over the GPX files; the traps are leaving pauses (time between segments and files) out of the moving time, interpolating each split's end in time, putting several files in time order (008's files are named in the reverse order), the partial last split and leaving it out of the fastest

Skill summary: From the GPX file a running watch or app exports, it works out the run's distance, moving time and per-kilometre or per-mile splits, the partial last split and the fastest whole split, joining several files of one run in time order

Background (non-technical general description): Runners record their runs with a watch or phone app, which saves the route as a GPX file: a list of GPS points with times. A split is the time taken for each kilometre or mile, which runners use to see whether they started too fast or held their pace. Pausing the watch at a traffic light or between intervals should not count, and a run sometimes ends up in two files when a watch dies or is stopped by mistake. The exact rules (earth radius, interpolation, rounding) are in the skill

## [ ] Task prompt

- Example: My watch died around 16k into my long run so I finished it on my phone. Both files are attached. Can you put them together and give me the km splits for the whole thing?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any runner with a GPX export can use it, and it can work together with other training or fitness skills
- Unique and specific to the task prompt: No
  - Reason: It works for any GPX run, in km or miles, from one file or several
- Reasonable: Yes
  - Reason: Runners ask for their splits and real moving time after a race or a paused run
- Why this specific skill: The earth radius, moving time without pauses, time interpolation at each boundary, the 0.01-unit partial split and the rounding decide every number
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: The expected lines are computed by verifiers/splits.py from the case's own GPX files in use-cases/files/ with the skill's rules (haversine R = 6371 km, segments sorted by start time, linear interpolation in time, partial split from 0.01 units); each verifier only names the unit the prompt asks for. Every rule and the answer format are in the skill
- Too vague, what it would miss: Not too vague; it compares every line in order, each time within 1 s and each distance within 0.01, the line count and the fastest split exactly
- Corner cases: The fastest split wins by only 1.5-2 s in 002, 003, 004, 006 and 007, so an agent with another earth radius (6371.0088 km, an ellipsoid) can name a different one and fail; the skill states the radius. A whole split ending within float error of a boundary is not an issue in these cases. Every pause in the files has a 0 m jump (the runner stood still), so the rule that distance across a pause doesn't count never changes an answer; only the pause time does

Feedback from human on verifiers:


## Updates from student PRs

### PR #60 (XcutingUnicorn235, rl218): rl218 tasks: fix schema-mapper and meeting-scheduler, add listening-recap, timesheet-invoice, run-splits
- Merged: yes
- What changed: new task. SKILL.md (km or mile splits from GPX: haversine with R = 6371 km, pauses between track segments and between files excluded, split boundaries interpolated in time, a partial last split, the fastest whole split); env/ with no dependencies; 10 cases with .gpx files (two files from a watch and a phone, the Chicago Marathon, a run saved as two activities, mile splits for a tempo run, a short night run); solver verifiers/splits.py and verifier_001-010, which allow 1 s and 0.01 units in canonical form.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all with prompts written by hand and different situations: 001 a single parkrun (5 km), 002 a 10k with two stops at lights, 003 a half marathon in miles with fractional-second times, 004 track intervals with 8 segments, 005 a trail run in miles with long breaks, 006 a watch file and a phone file (28.8 km), 007 a marathon with two short pauses (44 lines), 008 two files whose names (activity_a, activity_b) are in the reverse of time order with a 5 min gap, 009 mile splits of a tempo run (slow, fast, slow), 010 a short 3.3 km night run. 010 is the weakest: one file, one 20 s pause, nothing 001/002 don't already test. 001 and 004 have partial splits of 0.03 and 0.02 km, just above the 0.01 cut-off, which tests the rule.
- New problems:
  - The tracks are generated, not real or realistic (README: "starting files hold real or realistic data"). Every file starts at a rounded point and round time (001: lat 51.4613000, lon -0.1156000; 002, 003, 006, 007, 009, 010 start at :00 seconds); speed hardly varies (001: 3.34 ± 0.19 m/s). 7,293 of 8,388 points of 007 `Chicago_Marathon.gpx` are east of lon -87.61, reaching -87.556, in Lake Michigan, and the track covers none of the real course (north to Lincoln Park, west past -87.65). 001 `Brockwell_parkrun.gpx` spans 1.3 by 1.4 km and ends 1 km from its start, larger than the park, with elevation 123-149 m where Brixton is about 20-40 m. A runner's real export, or a real public course traced in order, would fix it.
  - Pauses in the middle of a marathon (007: 25 s and 40 s) are odd for a race; watches with auto-pause do this at aid stations, so it is a minor nit.
  - `./run.sh check task=run-splits` fails only on the 001-005 count line, as expected for a 10-case task; all ten EXPECTED compute (Python 3.13: `splits.py` uses `int | None`).
- **Suggested decision: revise-needed** — move from new to revise-needed: the skill, prompts and verifier are fine, but the GPX files should be real runs or realistic tracks on real routes (above all 007, which runs over the lake).
