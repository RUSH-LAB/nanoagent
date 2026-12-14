"""The offline gate: does a handbook mode keep every policy line that decides a case? No model is called.

    uv run reports/tss10/gate/gate.py

deciding_lines.json names, for each of the 100 cases, the facts its answer depends on, and for each fact one or
more alternative line ranges of the task's policy.txt (its "method" says how they were found). A fact is kept
when, for one of its ranges, every non-blank line is in a unit the mode sends; a case is kept when all its facts
are. The script prints each mode's kept cases and the share of words it sends, and fails unless mode bloom keeps
all 100 cases and compresses to the same bytes twice.
"""

import json
import sys
from pathlib import Path

from nanoagent.handbook import compress

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
# For grouping only (the compressor has no minimum size): a handbook of at least this many words is a long one.
LONG_WORDS = 3500
GATE = json.loads((HERE / "deciding_lines.json").read_text(encoding="utf-8"))


def sent_lines(text: str, mode: str) -> set[int]:
    """The 1-based numbers of the lines of ``text`` that mode ``mode`` sends."""
    lines = text.splitlines()
    made = compress.compress(text, mode)
    if made.sent != "compressed":
        return set() if mode == "none" else set(range(1, len(lines) + 1))
    units = compress.split_units(lines)
    keep = compress.select(lines, units, mode)
    if compress.render(lines, units, keep)[0] != made.text:
        raise SystemExit(f"gate.py: mode {mode} did not send the units it selected")
    return {number for i in keep for number in range(units[i][0], units[i][1] + 1)}


def missed_facts(text: str, sent: set[int], task: dict) -> dict[str, list[str]]:
    """Each case of ``task`` with the facts it loses, cases that keep all theirs left out."""
    lines = text.splitlines()

    def kept(fact: str) -> bool:
        return any(all(number in sent for number in range(first, last + 1) if lines[number - 1].strip()) for first, last in task["facts"][fact])

    missed = {case: [fact for fact in facts if not kept(fact)] for case, facts in task["cases"].items()}
    return {case: facts for case, facts in missed.items() if facts}


def measure(mode: str) -> dict:
    """Mode ``mode`` on every task: the cases that lose a fact, and the words read and sent."""
    tasks = {}
    for name, task in GATE["tasks"].items():
        text = (ROOT / task["policy"]).read_text(encoding="utf-8")
        made = compress.compress(text, mode)
        if compress.compress(text, mode).text.encode() != made.text.encode():
            raise SystemExit(f"gate.py: mode {mode} gave {name} two different texts")
        tasks[name] = {
            "cases": len(task["cases"]), "missed": missed_facts(text, sent_lines(text, mode), task),
            "words": made.words_in, "words_sent": made.words_sent, "sent": made.sent, "markers": made.markers, "sha256": made.sha256,
        }
    large = [task for task in tasks.values() if task["words"] >= LONG_WORDS]
    return {
        "mode": mode,
        "cases": sum(task["cases"] for task in tasks.values()),
        "cases_kept": sum(task["cases"] - len(task["missed"]) for task in tasks.values()),
        "share_sent": sum(task["words_sent"] for task in tasks.values()) / sum(task["words"] for task in tasks.values()),
        "share_sent_large": sum(task["words_sent"] for task in large) / sum(task["words"] for task in large),
        "tasks": tasks,
    }


def main() -> None:
    results = [measure(mode) for mode in compress.MODES]
    for result in results:
        print(f"{result['mode']:5s} keeps {result['cases_kept']:3d} of {result['cases']} cases, sends {result['share_sent']:.3f} of the words ({result['share_sent_large']:.3f} of the long handbooks')")
        for name, task in result["tasks"].items():
            if result["mode"] in ("bloom", "air"):
                print(f"      {name:42s} {task['words_sent']:6d} of {task['words']:6d} words ({task['sent']}), {len(task['missed'])} cases lose a fact")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    bloom = next(result for result in results if result["mode"] == "bloom")
    if bloom["cases_kept"] != bloom["cases"]:
        raise SystemExit(f"gate.py: mode bloom loses a deciding fact in {bloom['cases'] - bloom['cases_kept']} cases")


if __name__ == "__main__":
    main()
