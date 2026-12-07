import importlib.util
import json
import sys
import tempfile
import time
from pathlib import Path

V = Path(__file__).resolve().parents[1] / "verifiers"
sys.path.insert(0, str(V))


def run_with(reply):
    folder = Path(tempfile.mkdtemp())
    (folder / "transcript.json").write_text(json.dumps({"entries": [{"t": 0, "type": "assistant_message", "content": reply}]}))
    return folder


for n in "12345":
    began = time.time()
    spec = importlib.util.spec_from_file_location(f"v{n}", V / f"verifier_00{n}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    took = time.time() - began
    expected = module.EXPECTED
    good = module.check(run_with("Here is how I did it.\n\n<answer>\n" + "\n".join(expected) + "\n\n</answer>\n"))
    wrong = module.check(run_with("<answer>\n" + "\n".join(expected[:-1] + ["ZZZZ"]) + "\n</answer>"))
    order = module.check(run_with("<answer>\n" + "\n".join(expected[::-1]) + "\n</answer>"))
    none = module.check(run_with("no answer"))
    assert good["correct"] and not wrong["correct"] and not order["correct"] and not none["correct"], (good, wrong, order, none)
    print(n, f"{took:.2f}s", expected, "|", wrong["reason"])
