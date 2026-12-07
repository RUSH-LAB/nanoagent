"""Writes shape-scene-qa's files: each case's picture (the submission's scene image), and the verifier's copies of
the submission's object detection (detect.py without its bundled-scene tools) and question rules (questions.py).

    python3 gen.py <repo root>
"""

import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
T = REPO / "tasks/shape-scene-qa"
PLUGIN = REPO / "submissions/shape-scene-qa/src/plugin"
SCENES = {"001": ("scene-03", "worksheet.png"), "002": ("scene-11", "shapes.png"), "003": ("scene-19", "picture.png"),
          "004": ("scene-27", "IMG_2041.png"), "005": ("scene-35", "page7.png")}

for case, (scene, name) in SCENES.items():
    (T / f"use-cases/files/{case}").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(REPO / f"submissions/shape-scene-qa/ui/scenes/{scene}.png", T / f"use-cases/files/{case}/{name}")

source = (PLUGIN / "detect.py").read_text()
source = source[:source.index("@cache")].rstrip() + "\n"
source = source.replace("import re\nfrom functools import cache\nfrom pathlib import Path\n\n", "")
source = source.replace("from contract import Color, SceneInput, SceneObject, SceneOutput, Shape, Size",
                        "from contract import Color, SceneObject, Shape, Size")
start, end = source.index("# The scenes live"), source.index("BACKGROUND")
source = source[:start] + source[end:]
start, end = source.index("def scene_path"), source.index("def shape_of")
source = source[:start] + source[end:]
(T / "verifiers").mkdir(parents=True, exist_ok=True)
(T / "verifiers/detect.py").write_text(source)
shutil.copyfile(PLUGIN / "questions.py", T / "verifiers/questions.py")
