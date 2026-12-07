"""Writes ce52-pixel-layer-compositor's five Inkscape SVGs of 8x8 LED-matrix icons, use cases and verifiers:
python3 gen.py <repo>. Each scene is Inkscape layers of rectangles (one SVG unit is one LED)."""

import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/ce52-pixel-layer-compositor"
FILL = {"R": "#ff0000", "G": "#00ff00", "B": "#0000ff", "Y": "#ffff00", ".": "#000000"}

HEAD = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!-- Created with Inkscape (http://www.inkscape.org/) -->

<svg
   width="8mm"
   height="8mm"
   viewBox="0 0 8 8"
   version="1.1"
   id="svg1"
   inkscape:version="1.3.2 (091e20e, 2023-11-25)"
   sodipodi:docname="{name}"
   xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
   xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
   xmlns="http://www.w3.org/2000/svg"
   xmlns:svg="http://www.w3.org/2000/svg">
  <sodipodi:namedview
     id="namedview1"
     pagecolor="#ffffff"
     bordercolor="#000000"
     borderopacity="0.25"
     inkscape:showpageshadow="2"
     inkscape:pageopacity="0.0"
     inkscape:pagecheckerboard="0"
     inkscape:deskcolor="#d1d1d1"
     inkscape:document-units="mm"
     showgrid="true"
     inkscape:zoom="48"
     inkscape:current-layer="{current}">
    <inkscape:grid
       id="grid1"
       units="mm"
       originx="0"
       originy="0"
       spacingx="1"
       spacingy="1"
       empcolor="#0099e5"
       empopacity="0.30196078"
       color="#0099e5"
       opacity="0.14901961"
       empspacing="8"
       dotted="false"
       gridanglex="30"
       gridanglez="30"
       visible="true" />
  </sodipodi:namedview>
  <defs
     id="defs1" />
"""

# Each case: (file name, layers bottom first). A layer: (label, hidden, translate or None, rects);
# a rect: (id, x, y, width, height, colour letter).
CASES = {
    "001": ("heart.svg", [
        ("Layer 1", False, None, [
            ("rect1", 1, 1, 2, 1, "R"), ("rect2", 5, 1, 2, 1, "R"), ("rect3", 0, 2, 8, 2, "R"),
            ("rect4", 1, 4, 6, 1, "R"), ("rect5", 2, 5, 4, 1, "R"), ("rect6", 3, 6, 2, 1, "R"),
            ("rect7", 1, 2, 1, 1, "Y"),
        ]),
    ]),
    "002": ("smiley.svg", [
        ("face", False, None, [
            ("rect1", 1, 0, 6, 8, "Y"), ("rect2", 0, 1, 8, 6, "Y"),
        ]),
        ("features", False, None, [
            ("rect3", 2, 2, 1, 2, "."), ("rect4", 5, 2, 1, 2, "."), ("rect5", 2, 5, 4, 1, "."),
            ("rect6", 1, 4, 1, 1, "."), ("rect7", 6, 4, 1, 1, "."),
        ]),
        ("cheeks", False, None, [
            ("rect8", 1, 4, 1, 1, "R"),
        ]),
    ]),
    "003": ("sunset.svg", [
        ("sky", False, None, [("rect1", -2, -3, 12, 8, "B")]),
        ("sun", False, None, [("rect2", 5, 1, 5, 5, "Y"), ("rect3", 9, 0, 3, 3, "R")]),
        ("sea", False, None, [("rect4", -1, 5, 10, 4, "G"), ("rect5", 3, 5, 6, 1, "Y")]),
    ]),
    "004": ("battery.svg", [
        ("outline", False, None, [
            ("rect1", 0, 1, 7, 6, "G"), ("rect2", 7, 3, 1, 2, "G"), ("rect3", 1, 2, 5, 4, "."),
        ]),
        ("charge full", True, None, [("rect4", 1, 2, 5, 4, "G")]),
        ("charge low", False, None, [("rect5", 1, 2, 1, 4, "R")]),
        ("old sketch", True, None, [("rect6", 0, 0, 8, 8, "B")]),
    ]),
    "005": ("arrow.svg", [
        ("Layer 1", False, None, [("rect1", 0, 0, 8, 8, "B")]),
        ("arrow", False, (0, 1), [
            ("rect2", 1, 2, 4, 2, "Y"), ("rect3", 4, 0, 1, 6, "Y"), ("rect4", 5, 1, 1, 4, "Y"),
            ("rect5", 6, 2, 1, 2, "Y"),
        ]),
        ("dot", False, None, [("rect6", 0, 7, 1, 1, "R")]),
    ]),
}

PROMPTS = {
    "001": "I drew a little heart for the 8x8 LED matrix on my desk, it's heart.svg from Inkscape. What colour should "
           "each LED be?",
    "002": "Making a smiley for my RGB LED matrix badge. I did it in Inkscape with a few layers, smiley.svg. Can you "
           "tell me which colour every LED needs so I can put it in my Arduino sketch?",
    "003": "Here's my sunset design for the 8x8 matrix (sunset.svg). I wasn't careful to keep everything on the "
           "page, I just let the shapes run off the edges. What does each LED come out as?",
    "004": "battery.svg is the low battery icon for my matrix. I've been trying a few versions so there are some "
           "layers in there. Which colour is each LED?",
    "005": "My kid designed this arrow for our LED matrix in Inkscape, arrow.svg. Could you work out the colours, "
           "row by row?",
}


def svg(name, layers):
    visible = [i for i, layer in enumerate(layers) if not layer[1]]
    out = [HEAD.format(name=name, current=f"layer{visible[-1] + 1}")]
    for i, (label, hidden, translate, rects) in enumerate(layers, start=1):
        out.append(f'  <g\n     inkscape:label="{label}"\n     inkscape:groupmode="layer"\n     id="layer{i}"'
                   + ('\n     style="display:none"' if hidden else "")
                   + (f'\n     transform="translate({translate[0]},{translate[1]})"' if translate else "") + ">\n")
        for rid, x, y, w, h, colour in rects:
            out.append(f'    <rect\n       style="fill:{FILL[colour]};fill-opacity:1;stroke:none"\n       id="{rid}"\n'
                       f'       width="{w}"\n       height="{h}"\n       x="{x}"\n       y="{y}" />\n')
        out.append("  </g>\n")
    out.append("</svg>\n")
    return "".join(out)


VERIFIER = '''"""Use case {n} of ce52-pixel-layer-compositor: {name}."""

from leds import check_leds, leds

EXPECTED = leds("{n}/{name}")


def check(run):
    return check_leds(run, EXPECTED)
'''

for n, (name, layers) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(svg(name, layers), encoding="utf-8")
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, name=name), encoding="utf-8")
    case = {"prompt": PROMPTS[n], "verifier": f"verifiers/verifier_{n}.py", "files": {name: f"use-cases/files/{n}/{name}"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
print("written")
