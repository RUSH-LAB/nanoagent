# [ ] metro-route-planner

**Decision: Revise. The question is realistic (the fastest BART route, often around a closed station), but no rider downloads BART's timetable file (GTFS) from its developer page to ask for a route, so the prompts are too technical. Have the rider ask only the question and the agent download BART's official public timetable from bart.gov itself, keeping the closures, which map apps usually do not know about, as the reason the skill is needed; the checker uses a saved copy of the same timetable, refreshed when BART updates its schedule**

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, public transit

Difficulty: Medium
  - Reason: The agent has to build the network from the real BART timetable files (platforms grouped into stations, bus bridges counted as rides, the usual minutes between stations), then search for the fastest route around closed stations, which is not always the one with the fewest stops

Skill summary: A BART rider in the San Francisco Bay Area asks for the fastest way between two stations, sometimes with a station closed (police activity, weekend track work), and attaches BART's published timetable file; it works out the fastest route and its minutes from the timetable, never passing through a closed station, or says there is no way; for example, from Oakland airport to Powell Street takes 30 minutes through Coliseum, Fruitvale, Lake Merritt, West Oakland, Embarcadero and Montgomery Street, and from MacArthur to Fruitvale there is no way when 12th Street Oakland is closed

Background (non-technical general description): Transit agencies publish their timetables in a standard file format (GTFS), the same files that apps such as Google Maps read to give directions. Riders want the fastest way between two stations, and when a station is closed the usual route may no longer work

## [ ] Task prompt

- Example: 12th Street Oakland City Center is closed right now because of police activity. Can I still get from MacArthur to Fruitvale on BART, and if so what's the fastest way? I grabbed BART's GTFS file from their developer page.
- Natural or too structured: Too structured
  - Reason: A rider would not download BART's timetable file from its developer page before asking for a route

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a GTFS feed can use it, and it works together with other transit skills
- Unique and specific to the task prompt: No
  - Reason: It works for any two stations and any closures on the feed
- Reasonable: No
  - Reason: The question is real, but the rider attaching BART's developer timetable file is not
- Why this specific skill: It explains how to read the standard timetable files (platforms under stations, bus bridges, the usual minutes between stations) and to ignore waiting and changes, so every answer counts minutes the same way
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the fastest route the prompt asks for. The network is built from the case's google_transit.zip by trips.py and routes.py, any valid route as fast as the best is accepted, and the Minutes and Route lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks the total minutes, that the route is valid, avoids closed stations and ends at the right stations
- Corner cases: Case 001 expects "no route": with 12th Street closed, MacArthur cannot reach Fruitvale without passing through it. In real life trains often run through a station closed for police activity without stopping, so a rider might still get through, but the skill says a route never passes through a closed station. Case 003 goes 24th Street, Daly City, then back to Balboa Park, because the feed adds a bus bridge for the Glen Park closure. Seconds in the times are dropped when minutes are computed (trips.py:25), which the skill does not say. The first line must match Minutes exactly and station names are case-sensitive. A closed start or goal station is not handled, but no case has one A more natural version would have the agent download BART's timetable from bart.gov itself instead of the rider attaching it, at the cost of the answer key going stale whenever BART updates its schedule, so the attached file is kept for now.

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #75 (howardlinn, cl330): Tasks (cc365, cl330): fixes and use cases 006–010 for our ten tasks

- Merged: yes (the merge keeps staff's removal of bloom-memory-auditor, browsing-retry-auditor and dead-end-escape-route)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) on the same BART GTFS feed as 001–005, each attaching google_transit.zip (closures a bus bridge gets round in 007 and 010, none in 009); skill and solver unchanged
- Review points it touches: Decision (revise: the rider should ask only the question and the agent download BART's timetable): not addressed; the new prompts still attach the GTFS zip ("The GTFS zip from BART's site is attached"). Verifier: the 10-case check passes on the merged branch
- Your update:

### PR #76 (howardlinn, cl330): Harness pi-already-tried, gpt-oss-120b model, and report (cc365, cl330)

- Merged: yes: its task changes are those of #75; its own part is the pi variant harnesses/pi-already-tried and reports/cc365; benchmark/config.yaml and run.py keep the openai/gpt-oss-120b entry already on the branch
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) on the same BART GTFS feed as 001–005, each attaching google_transit.zip (closures a bus bridge gets round in 007 and 010, none in 009); skill and solver unchanged
- Review points it touches: Decision (revise: the rider should ask only the question and the agent download BART's timetable): not addressed; the new prompts still attach the GTFS zip ("The GTFS zip from BART's site is attached"). Verifier: the 10-case check passes on the merged branch
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Revise: the rider should only ask the question and the agent should fetch BART's timetable from bart.gov | Still holds: all ten prompts still attach the GTFS zip |
| Task prompt | Too structured (001: "I grabbed BART's GTFS file from their developer page") | Still too structured. New case 006: "I just started a job near Pleasant Hill BART and for now I'm staying with my cousin near Berryessa. … I downloaded BART's GTFS feed and attached it." The questions are natural, but every one of 006-010 ends with the rider attaching the feed |
| Skills | Bundle that reads GTFS (platforms under stations, bus bridges, usual ride minutes), routes around closures | Unchanged (`git diff 5e473e8e4 HEAD` shows no change under skill/) |
| Verifier | Code builds the network from the case's google_transit.zip (trips.py, routes.py) and accepts any route as fast as the best | Unchanged; verifier_006-010 call the same `expected`/`check_route` with the start, goal and closures. Every rule it checks is in SKILL.md. `./run.sh check task=metro-route-planner` fails only on the expected 5-case count |
| Use cases | 001-005: no route (001), platform names (002), Glen Park bus bridge (003), whole system (004), bus bridge loses to trains (005) | 001-010, same feed (files 006-010 are byte-identical to 001's). 007 is new in substance (Fremont closed, only the Union City-Warm Springs bus bridge gets round it). The rest repeat older shapes: 006 and 008 are plain no-closure rides like 002/004/005; 009 is a second "no route" like 001; 010 uses the same 24th Street-Daly City bus bridge as 003 |
| Difficulty | Medium | Medium; no harder cases added |

- Open points from the staff review:
  - Prompts attach BART's developer GTFS file: still open, e.g. use-cases/007.json:2 "The GTFS zip from BART's site is attached", use-cases/009.json:2 "Feed attached."
  - Seconds dropped when computing minutes (trips.py:19-21), not stated in the skill: no effect on answers, since every arrival and departure time in the feed ends in `:00`.
  - Closed start or goal station not handled: still no case has one (006-010 closures are all intermediate stations).
  - Trains running through a station closed for police activity (001): unchanged; the skill's rule decides it.
- New problems: 006-010 add little coverage: 4 of 5 repeat a scenario 001-005 already test (006/008 no closures, 009 no route, 010 the 003 bus bridge).
- **Suggested decision: revise-needed** — The staff's revision (the rider only asks, the agent downloads BART's timetable) is not done in any case, and most new cases repeat old scenarios.
