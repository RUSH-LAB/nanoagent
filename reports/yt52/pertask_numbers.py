r"""Write reports/yt52/pertask.tex: a Right and a Runs macro per task, harness and model,
read from reports/yt52/task0.tex (which make_numbers.py writes from the runs).
Run from the top of the repo:  python3 reports/yt52/pertask_numbers.py
Macro example: \YtConceptNormalizeClaudeLshGptOssRight  (Yt = Yin Min's tasks)."""
import re
from pathlib import Path

here = Path(__file__).resolve().parent
src = (here / "task0.tex").read_text()

def camel(s):
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z]+", s) if w and not w.isdigit())

MODELS = {"gpt-oss": "GptOss", "deepseek": "Deepseek"}
task, out, seen = None, [], set()
for line in src.splitlines():
    m = re.search(r"gapmap-([a-z-]+)", line)
    if m and "&" not in line and "case" not in line.lower():
        task = camel(m.group(1))
        continue
    if task is None or "&" not in line:
        continue
    cells = [c.strip().rstrip("\\").strip() for c in line.split("&")]
    right = next((c for c in cells if re.fullmatch(r"\d+/\d+", c)), None)
    if right is None or len(cells) < 3:
        continue
    model = next((v for k, v in MODELS.items() if k in cells[0].lower()), None)
    if model is None:
        continue
    harness = camel(cells[1])
    r, n = right.split("/")
    name = f"Yt{task}{harness}{model}"
    if name in seen:
        continue
    seen.add(name)
    out.append(f"\\newcommand{{\\{name}Right}}{{{r}}}")
    out.append(f"\\newcommand{{\\{name}Runs}}{{{n}}}")

(here / "pertask.tex").write_text("\n".join(out) + "\n")
print(f"wrote {here / 'pertask.tex'}: {len(seen)} task-harness-model rows")

