"""Write binge-watch-planner's five use cases (the verifiers come from gen.py). Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/binge-watch-planner"
PROMPTS = {
    "001": "Can you plan my TV for this week? I want to get through Glass Harbour first, then The Ninth Kitchen, then Saltmarsh. Glass Harbour has four episodes left, 45, 60, 50 and 40 minutes long, and it leaves the service on Tuesday at 9pm. The Ninth Kitchen is three episodes of 30, 30 and 60 minutes, and Saltmarsh is two, 25 and 50 minutes. I'm free Monday from 7 to 7:45pm and again from 8 to 9pm, Tuesday 8 to 9pm at my sister's and then 9 to 10pm once I'm home, Wednesday night from 11pm until 12:40am, Friday 7 to 8pm and Saturday 10 to 11am. What do I end up watching each day?",
    "002": "I'm on episode 5 of Copper Line and it leaves on Thursday at 10pm. Episodes 5, 6 and 7 are 50 minutes each and the finale, episode 8, is 55. I've got Monday 8 to 9pm, Tuesday 8:30 to 9:30pm, Thursday 9:10 to 10pm and Friday 8 to 9pm. How far do I get?",
    "003": "This week's queue, in order: Orbital, five episodes of 58 minutes each. Then Hollow Pines, two 40 minute episodes, which leaves at 11:59pm on Wednesday. Then Night Ferry, two half hour episodes. My free time is 9 to 10pm on Monday, Tuesday and Thursday, and Saturday 2 to 3:30pm. Can you plan it out for me?",
    "004": "Planning the week's watching. I'm partway through Bright Fields, episodes 3 and 4 are 45 minutes each and episode 5 is 70, and it's leaving at 10pm on Wednesday. After that comes Deep Shelf, three 25 minute episodes, then Marrow, a single hour-long special (call it episode 1). I only have Tuesday 8 to 8:50pm, Wednesday 9 to 10:20pm and a late one on Friday from 11:35pm to 1am. What gets watched when?",
    "005": "I mostly watch on my commute and at home. Westward first, I'm on episode 7: episodes 7 and 8 are 42 minutes and the finale, episode 9, is 95. Then Small Hours, three 22 minute episodes. On Monday I've got the train in from 8:10 to 8:55am, the train home from 5:30 to 6:15pm and then 6:15 to 7:15pm on the sofa. Wednesday I have the same train home and sofa times. Saturday it's 9 to 10am on the treadmill and 10 to 11am after. Plan my week?",
}
for case, prompt in PROMPTS.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
