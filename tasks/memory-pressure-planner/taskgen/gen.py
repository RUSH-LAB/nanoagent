"""Writes memory-pressure-planner's cases (use case and verifier; the person lists the open apps in the message) and
prints each answer next to what its plausible misreadings give. Case 001 is the student's old example. Run from the
repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/memory-pressure-planner")
sys.path.insert(0, str(TASK / "verifiers"))
from apps import App, apps_of, cheapest, protected, solve, used  # noqa: E402

# case: (OS MB, target MB, [(app, MB, in use, unsaved work, seconds to reopen)])
CASES = {
    "001": (1500, 12000, [
        ("Editor", 4000, True, False, 10), ("Music", 800, False, False, 5), ("Chat", 1200, False, False, 8),
        ("Browser", 2600, False, False, 15), ("Mail", 900, False, False, 6), ("Sheets", 1500, False, True, 12),
        ("Photos", 3000, False, False, 20), ("Notes", 400, False, False, 2), ("Docker", 2200, False, False, 25),
        ("Maps", 600, False, False, 4)]),
    # the cheapest set skips the biggest app: closing largest first costs more
    "002": (2200, 9000, [
        ("Xcode", 3100, True, False, 40), ("Simulator", 2400, False, False, 30), ("Slack", 900, False, False, 9),
        ("Safari", 1300, False, False, 6), ("Spotify", 500, False, False, 4), ("Preview", 700, False, False, 2),
        ("Figma", 1100, False, False, 12)]),
    # nothing to do: already under the target
    "003": (1800, 8000, [
        ("Terminal", 300, True, False, 1), ("Firefox", 2100, False, False, 7), ("Zoom", 800, False, False, 10),
        ("Calendar", 200, False, False, 2)]),
    # the cheap big app has unsaved work, so it must stay; the plan has to use the others
    "004": (2000, 10000, [
        ("Word", 2600, False, True, 3), ("Excel", 1900, False, False, 11), ("Teams", 1500, False, False, 14),
        ("Outlook", 1200, False, False, 8), ("Edge", 2300, True, False, 5), ("OneNote", 600, False, False, 3),
        ("Photoshop", 2100, False, False, 22)]),
    # impossible: the app in use and the one with unsaved work hold too much
    "005": (3000, 7000, [
        ("Blender", 5200, True, False, 35), ("Krita", 1800, False, True, 9), ("Discord", 700, False, False, 8),
        ("Steam", 900, False, False, 20), ("Chrome", 1100, False, False, 5)]),
}
# Each person lists their open apps in their own words; the facts are CASES's, nothing else.
PROMPTS = {
    "001": "Before I kick off the render I want my laptop down to 12000 MB used. It's sitting at 18.7 GB right now, and"
           " the OS itself eats about 1500 MB. I'm working in Editor (4000 MB, about 10 seconds to come back), and Sheets"
           " has stuff I haven't saved (1500 MB, 12 s). Everything else that's open: Photos 3000 MB and 20 s to reopen,"
           " Browser 2600 MB and 15 s, Docker 2200 MB but slow to restart at 25 s, Chat 1200 MB and 8 s, Mail 900 MB and"
           " 6 s, Music 800 MB and 5 s, Maps 600 MB and 4 s, Notes 400 MB and 2 s. What should I quit so I lose the"
           " least time reopening things?",
    "002": "Xcode keeps getting killed mid-build. I need used memory at 9000 MB or less, and macOS alone is about 2200 MB."
           " Xcode is what I'm working in, 3100 MB, and it takes a painful 40 seconds to relaunch. The Simulator is at"
           " 2400 MB and needs 30 seconds to boot again. The small stuff: Safari 1300 MB, Figma 1100 MB, Slack 900 MB,"
           " Preview 700 MB and Spotify 500 MB, which come back in 6, 12, 9, 2 and 4 seconds. Which apps should I close"
           " to waste the least time reopening them?",
    "003": "Do I need to close anything to get under 8000 MB? System overhead is about 1800 MB. I'm in Terminal (300 MB),"
           " and I've also got Firefox at 2100 MB, Zoom at 800 MB and Calendar at 200 MB. Reopening takes about 1 second"
           " for Terminal, 7 for Firefox, 10 for Zoom and 2 for Calendar.",
    "004": "The lobby kiosk PC is swapping. Windows takes around 2000 MB and we want the whole machine at 10000 MB used or"
           " less. I'm on it now in Edge (2300 MB, restarts in 5 s), and Word has a document open that nobody has saved"
           " (2600 MB, 3 s). The rest, with how long each takes to start back up: Photoshop 2100 MB and 22 s, Excel"
           " 1900 MB and 11 s, Teams 1500 MB and 14 s, Outlook 1200 MB and 8 s, OneNote 600 MB and 3 s. Which apps do we"
           " close for the least reopen time?",
    "005": "Can I get my workstation down to 7000 MB used without losing anything? The OS uses 3000 MB. I'm in the middle"
           " of a Blender scene (5200 MB, 35 s to reopen) and Krita has a painting I haven't saved (1800 MB, 9 s)."
           " Besides those there's Chrome at 1100 MB, Steam at 900 MB and Discord at 700 MB, which take 5, 20 and 8"
           " seconds to come back.",
}


VERIFIER = '''"""Use case {case} of memory-pressure-planner: which open apps to close to get used memory to {target} MB or less,
the OS taking {os} MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = {os}, {target}  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
{rows}
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
'''

for case, (os_mb, target, listed) in CASES.items():
    prompt = PROMPTS[case]
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    rows = "\n".join(f"    {row!r}," for row in listed).replace("'", '"')
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, os=os_mb, target=target,
                                                                            rows=rows), encoding="utf-8")
    apps = apps_of(listed)
    need, best, example = solve(apps, os_mb, target)
    greedy, freed = 0, 0
    for app in sorted((a for a in apps if not protected(a)), key=lambda a: -a.memory_mb):
        if freed >= need:
            break
        freed, greedy = freed + app.memory_mb, greedy + app.reopen_s
    unprotected = cheapest([App(a.name, a.memory_mb, "background", False, a.reopen_s) for a in apps], need)
    print(case, "used", used(os_mb, apps), "need", need, example, "| greedy", greedy if freed >= need else None,
          "| protection ignored", unprotected)
