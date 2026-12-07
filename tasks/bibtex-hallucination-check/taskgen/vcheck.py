"""Each verifier: right for the literal answer (with free text around it), wrong with one verdict flipped; timing."""

import importlib.util
import json
import sys
import tempfile
import time
from pathlib import Path

T = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(T / "verifiers"))


def run_with(text):
    d = Path(tempfile.mkdtemp())
    (d / "transcript.json").write_text(json.dumps({"entries": [{"t": 0, "type": "assistant_message", "content": text}]}))
    return d


for c in ["001", "002", "003", "004", "005"]:
    t0 = time.time()
    spec = importlib.util.spec_from_file_location(f"v{c}", T / f"verifiers/verifier_{c}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dt = time.time() - t0
    lines = [f"{k}: {v}" for k, v in m.EXPECTED]
    good = m.check(run_with("Here is what I found.\n\n<answer>\n" + "\n".join(lines) + "\n</answer>\n"))
    flipped = list(lines)
    i = len(flipped) // 2
    flipped[i] = flipped[i].replace("real", "hallucinated") if flipped[i].endswith("real") else flipped[i].replace("hallucinated", "real")
    bad = m.check(run_with("<answer>\n" + "\n".join(flipped) + "\n</answer>"))
    print(c, f"{dt:.2f}s", good["correct"], bad["correct"], bad["reason"])
