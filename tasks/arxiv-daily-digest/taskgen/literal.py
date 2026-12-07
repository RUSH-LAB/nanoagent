"""Build, for each case, a run folder that follows the skill literally (PDFs downloaded once into pdfcache/), and check verifiers:
right for it, and wrong when one value is changed."""
import importlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

V = Path(__file__).resolve().parents[1] / "verifiers"
sys.path.insert(0, str(V))
HERE = Path(__file__).resolve().parent
os.makedirs(HERE / "pdfcache", exist_ok=True)


def pdf(arxiv_id):
    path = HERE / "pdfcache" / f"{arxiv_id}v1.pdf"
    if not path.exists():
        subprocess.run(["curl", "-sSfL", "-A", "Mozilla/5.0", "-o", str(path), f"https://arxiv.org/pdf/{arxiv_id}v1"], check=True)
        time.sleep(2)
    return path


def make_run(folder, lines, folders, reply_extra="Here is the digest.\n\n"):
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "workspace").mkdir(parents=True)
    for name, arxiv_id in folders.items():
        (folder / "workspace/docs/raw" / name).mkdir(parents=True)
        os.link(pdf(arxiv_id), folder / "workspace/docs/raw" / name / f"{arxiv_id}v1.pdf")
    reply = reply_extra + "<answer>\n" + "\n".join(lines) + "\n</answer>\n"
    (folder / "transcript.json").write_text(json.dumps({"entries": [{"t": 0, "type": "assistant_message", "content": reply}]}))


for case in ["001", "002", "003", "004", "005"]:
    t = time.time()
    mod = importlib.import_module(f"verifier_{case}")
    lines = mod.EXPECTED["answer"]
    folders = {k.split("/")[2]: k.split("/")[3].removesuffix("v1.pdf") for k in mod.EXPECTED["files"]}
    print(f"== {case}: {len(lines)} lines, computed in {time.time() - t:.2f}s")
    for line in lines:
        print("  ", line[:160])
        assert line.count(" | ") == 2, line
    for name in folders:
        print("   docs/raw/" + name)
    run = HERE / "runs" / case
    make_run(run, lines, folders)
    t = time.time()
    print("  literal:", mod.check(run), f"{time.time() - t:.2f}s")
    # one value changed: a title, a dropped author, an extra paper's folder, a latest-version PDF
    bad = list(lines)
    bad[0] = bad[0].replace(" | ", " | X", 1)
    make_run(run, bad, folders)
    print("  title changed:", mod.check(run))
    make_run(run, lines[:-1], folders)
    print("  last line dropped:", mod.check(run))
    first = sorted(folders)[0]
    make_run(run, lines, {**{k: v for k, v in folders.items() if k != first}, first.replace("-", "_", 1): folders[first]})
    print("  folder renamed:", mod.check(run))
    make_run(run, lines, folders)
    victim = run / "workspace/docs/raw" / first / f"{folders[first]}v1.pdf"
    victim.unlink()
    victim.write_bytes(b"%PDF-1.5\nnot the paper\n")
    print("  wrong pdf:", mod.check(run))

    # the latest version's PDF where the paper has several, and the check's own text PDF
    make_run(run, lines, folders)
    for k, text in mod.EXPECTED["files"].items():
        p = run / "workspace" / k
        p.unlink()
        p.write_text(text)
    print("  text PDFs from EXPECTED:", mod.check(run))
    p = run / "workspace" / next(iter(mod.EXPECTED["files"]))
    p.write_text(text.replace("v1  [", "v2  ["))
    print("  text PDF stamped v2:", mod.check(run))
