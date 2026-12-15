r"""Split reports/yt52/task0.tex (written by make_numbers.py) into
  task0_tables.tex   - each task's heading and table, followed by its commonest wrong answers (Section 0)
  task0_failures.tex - each task's heading and its list of failed runs (appendix)
The generated task0.tex itself is not changed; every count is computed here from its failure lists.
Run from the top of the repo after make_numbers.py:
  python3 reports/yt52/split_task0.py"""
import re
from collections import Counter, defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
lines = (here / "task0.tex").read_text().splitlines()

MODEL = r"(?:gpt-oss-120b|deepseek-v4\.1-flash-1017)"
NOT_WRONG = re.compile(r"no .{0,40}answer.{0,40}block|timed out|OpenRouter|Error|error code", re.I)


def entries(text):
    """Yield (case, reason) from a 'Failures: model, harness, case 001: reason; model, ...' text."""
    text = re.sub(r"^\s*(\\noindent\s*)?Failures:\s*", "", text)
    for part in re.split(r";\s*(?=" + MODEL + r",)", text):
        m = re.match(MODEL + r",\s*[^,]+,\s*case\s*(\d+):\s*(.*)", part.strip(), re.S)
        if m:
            yield m.group(1), m.group(2).strip().rstrip(".").strip()


def key(reason):
    k = re.sub(r"\\textquotesingle\{\}.*?\\textquotesingle\{\}", "Q", reason)
    k = re.sub(r"[’'`].*?[’']", "Q", k)
    k = re.sub(r"\[[^\]]*\]", "L", k)
    k = re.sub(r"\S+\.csv", "F", k)
    return re.sub(r"\d+", "N", k)


def short(text, n=150):
    if len(text) > n:
        text = text[:n].rsplit(" ", 1)[0]
        text = re.sub(r"\s*\S*\\\S*$", "", text) + " \\ldots"
    text += "}" * max(0, text.count("{") - text.count("}"))
    return text


def summary(fail_text):
    wrong = [r for _, r in entries(fail_text) if not NOT_WRONG.search(r)]
    if not wrong:
        return None
    groups = defaultdict(list)
    for r in wrong:
        groups[key(r)].append(r)
    top = sorted(groups.values(), key=len, reverse=True)[:3]
    parts = [f"{len(g)}$\\times$, e.g.\\ \\emph{{{short(Counter(g).most_common(1)[0][0])}}}" for g in top]
    return ("\\noindent Commonest wrong answers: " + "; ".join(parts)
            + ". Every failed run is listed in the appendix.\n")


tables, failures = [], []
heading, fail_buf = None, []


def flush():
    global fail_buf
    if fail_buf:
        text = " ".join(l.strip() for l in fail_buf)
        failures.extend(["", heading or ""] + fail_buf)
        s = summary(text)
        if s:
            tables.extend([s, ""])
        fail_buf = []


in_fail = False
for line in lines:
    is_heading = ("gapmap-" in line and "&" not in line and "case" not in line.lower()
                  and "Failures" not in line)
    if is_heading:
        flush()
        in_fail = False
        heading = line
        tables.append(line)
        continue
    if "Failures" in line:
        in_fail = True
    if in_fail:
        if line.strip():
            fail_buf.append(line)
            continue
        in_fail = False
        flush()
    tables.append(line)
flush()

(here / "task0_tables.tex").write_text("\n".join(tables) + "\n")
(here / "task0_failures.tex").write_text("\n".join(failures).lstrip("\n") + "\n")
n_fail = sum(1 for l in failures if "Failures" in l)
n_sum = sum(1 for l in tables if l.startswith("\\noindent Commonest"))
print(f"wrote task0_tables.tex and task0_failures.tex ({n_fail} failure lists, {n_sum} summaries)")
