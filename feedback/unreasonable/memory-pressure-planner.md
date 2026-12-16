# [ ] memory-pressure-planner

**Decision: Drop. "Which apps should I close?" is a real question, but this version is a textbook combination puzzle (free at least so much memory for the least total reopen time) with made-up reopen times that nobody knows or optimizes, and any model can solve it with a short script without the skill**

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, memory management

Skill summary: It chooses which open apps to close to bring a machine's memory use down to a target, never touching the app in use or anything with unsaved work, while keeping the total time to reopen as small as possible

Background (non-technical general description): When a computer runs low on memory, the user or the operating system has to close some open applications to free space. A sensible choice weighs how much memory each app frees against how annoying it is to reopen and whether it holds unsaved work. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Premiere keeps choking halfway through exports, and Activity Monitor says 18.7 GB used. I'd like to be at 12000 MB or under before I start tonight's render. macOS itself takes about 1500 MB. Premiere Pro is the one I'm working in (4000 MB, about 10 s to reopen), and Numbers has a budget open I haven't saved (1500 MB, 12 s). Here's the rest of what's open, with how long each takes to come back:

  Lightroom - 3000 MB, 20 s
  Safari - 2600 MB, 15 s
  Docker Desktop - 2200 MB, 25 s (ugh)
  Slack - 1200 MB, 8 s
  Mail - 900 MB, 6 s
  Music - 800 MB, 5 s
  Maps - 600 MB, 4 s
  Notes - 400 MB, 2 s

  What should I quit so I lose the least time reopening stuff?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a computer short of memory can use it, and it works together with other system skills
- Unique and specific to the task prompt: No
  - Reason: It works for any target, OS memory and list of apps
- Reasonable: No
  - Reason: The question is real, but the version that needs work (the least total reopen time) is an invented textbook puzzle
- Why this specific skill: It needs the exact rules for protected apps and the cheapest set, not closing the biggest apps first
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the apps to close that the prompt asks for. The least reopen time is computed from the prompt's apps by cheapest() in apps.py (a knapsack table), any set that frees enough at that cost is accepted, and the Close and Reopen time lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; a set that frees too little, closes a protected app or costs more than the least is rejected
- Corner cases: The apps are typed into each verifier by hand from the prompt. Names must be in A-Z order by Python sort, so upper case sorts before lower case. A repeated app name or a wrong total in the answer is rejected. None found otherwise

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #102 (pahchangarg, pp63): Pahchan Garg (pp63) - task submissions
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: skill/free-memory/SKILL.md: the apps now come from an exported process list, a CSV with one row per process (process, app, memory in MB), an app's memory the sum of its processes, and reopen times from the person's notes, one app per line; the rules (cheapest set, protected apps, not possible, 'a short script that tries them is the reliable way') are unchanged. Cases 001-005: the per-app numbers moved from the prompts into activity_monitor.csv / task_manager.csv / processes.csv and reopen_times.txt; each app's total equals its old prompt number, so their answers are unchanged. verifiers/apps.py: new listed_from_files sums rows by app and parses 'App: 12 s' lines; verifier_001-005 call it instead of a typed-in app list. Cases 006-010 added in the same form
- Review points it touches: Decision: the task stays dropped (unreasonable/). The revision moves the same knapsack puzzle and its reopen times from the prompt into files and adds a per-app sum; the reopen times are still the person's own list (reopen_times.txt), and the skill still says a short script that tries combinations is the reliable way. Task prompt: every prompt now names its files (001 'I saved Activity Monitor's memory list as activity_monitor.csv … and reopen_times.txt is my note'); Activity Monitor and Task Manager do not export a CSV with an App column. Verifier: EXPECTED is now computed from the case's files instead of a typed-in list
- Your update:
