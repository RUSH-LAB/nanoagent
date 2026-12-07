"""Write ce52-subtitle-gap-planner's five use cases (gen.py writes the files and verifiers). Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/ce52-subtitle-gap-planner"
CASES = {
    "001": ("The.Long.Field.S01E03.srt", "The subtitles in The.Long.Field.S01E03.srt come up a second and a half late (1.5 s exactly, I checked against the audio). Can you fix the timing? The episode is 42:17 long, and our player wants at least 100 ms between one subtitle and the next."),
    "002": ("harbour_lights_final.srt", "harbour_lights_final.srt is 2.3 seconds early all the way through. Please shift it so it lines up with the picture. The film is 11:48 long and the festival wants at least 80 ms between subtitles."),
    "003": ("lecture-04-en.srt", "Could you clean up lecture-04-en.srt? It runs 0.4 s behind the video, and the uploader rejects files with subtitles closer than 120 milliseconds apart. The video is 1:02:10 long."),
    "004": ("interview_raw.srt", "interview_raw.srt is in sync, but the cues are crammed together and our player needs at least 200 ms between them. Can you space them out? The video is 8:05."),
    "005": ("pilot_cold_open.srt", "pilot_cold_open.srt is 2.5 seconds late. Episode length is 47:30. Keep at least a tenth of a second between subtitles please."),
}
for case, (name, prompt) in CASES.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
