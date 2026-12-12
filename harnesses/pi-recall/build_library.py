"""Build library.json, pi-recall's memory of verified solutions, from finished runs in outputs/. Deterministic, no model.

    uv run harnesses/pi-recall/build_library.py

1. Harvest: from every run of a use case 001-005 (never 006-010, the held-out cases) whose verifier said right, the
   run's program: the Python its tool calls ran without error, in order, each a heredoc (python3 - <<'EOF' ... EOF,
   cat > x.py <<EOF ... EOF) or python3 -c "...", with the run's absolute paths replaced by placeholders.
2. Deduplicate: each program, its literals blanked, is a set of 5-token shingles. A MinHash signature of K hashes estimates the Jaccard
   similarity of two scripts; LSH with BANDS bands of ROWS rows proposes candidate pairs in one pass over the
   signatures (no all-pairs comparison), and a candidate pair whose estimated similarity is at least SAME is merged
   (union-find). Each group keeps its shortest program, the most concise verified solution, and counts the runs it covers.
3. Write library.json: the SKILL.md of each task's skill, which recall hands back with the program so the agent need not
   read it separately, and each entry's skill, the request it was written for, the program, how many verified runs it
   stands for, and the MinHash signature of its request, which recall_server.py compares queries against.
"""

import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
K, BANDS, ROWS, SAME = 128, 32, 4, 0.6
PRIME = (1 << 61) - 1
TASKS = ["mnist-math", "shape-scene-qa", "tic-tac-toe-best-move", "tsp-map", "cinema-seat-map",
         "receipt-top-item", "photo-editor", "caption-writer", "svg-chart-qa", "puzzle-solver"]
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\s*\1\s*(?:\n|$)", re.S)
INLINE = re.compile(r"python3?\s+-c\s+(['\"])(.*?)(?<!\\)\1", re.S)


def coefficients():
    """K fixed (a, b) pairs for the hash functions (a * x + b) mod PRIME, from SHA-256 of their index."""
    pairs = []
    for i in range(K):
        digest = hashlib.sha256(f"minhash-{i}".encode()).digest()
        pairs.append((int.from_bytes(digest[:8], "big") % (PRIME - 1) + 1, int.from_bytes(digest[8:16], "big") % PRIME))
    return pairs


COEFFICIENTS = coefficients()


def shingles(text, size):
    tokens = re.findall(r"\w+|[^\w\s]", text.lower())
    return {" ".join(tokens[i:i + size]) for i in range(max(1, len(tokens) - size + 1))}


def structure(code):
    """The code with its literals blanked (strings to S, numbers to N), so scripts that differ only in a case's data
    compare as the same."""
    code = re.sub(r"(\"\"\"|\'\'\'|\"|\')(?:\\.|(?!\1).)*?\1", " S ", code, flags=re.S)
    return re.sub(r"\b\d+(?:\.\d+)?\b", " N ", code)


def signature(items):
    """The MinHash signature of a set of strings: for each hash function, the least hash over the set."""
    values = [int.from_bytes(hashlib.blake2b(item.encode(), digest_size=8).digest(), "big") for item in items]
    return [min((a * v + b) % PRIME for v in values) for a, b in COEFFICIENTS]


def similarity(one, two):
    """The MinHash estimate of Jaccard similarity: the share of hash functions whose minima agree."""
    return sum(x == y for x, y in zip(one, two)) / K


def scripts(arguments, workspace):
    """The Python a tool call ran (or wrote to a .py file), each with the run's absolute paths made placeholders and
    its blank and comment lines dropped."""
    text = "\n".join(value for value in arguments.values() if isinstance(value, str))
    text = text.replace(workspace, "<workspace>")
    text = re.sub(r"/\S*?/\.cache/taskbench/\w+", "<sandbox>", text)
    found = [body for _, body in HEREDOC.findall(text)] + [body for _, body in INLINE.findall(text)]
    if str(arguments.get("path", "")).endswith(".py") and isinstance(arguments.get("content"), str):
        found = [arguments["content"]]
    found = ["\n".join(line for line in body.splitlines() if line.strip() and not line.strip().startswith("#")) for body in found]
    return [body for body in found if len(body.splitlines()) >= 3 and re.search(r"\b(import|def|print)\b", body)]


def harvest():
    """Every (task, case, prompt, script) from the right runs of cases 001-005 in outputs/."""
    skill = {task: next((ROOT / "tasks" / task / "skill").iterdir()).name for task in TASKS}
    found = []
    for result in sorted((ROOT / "outputs").glob("task-*--case-*/result.json")):
        name = result.parent.name
        task, case = re.match(r"task-(.+?)--task-code-hash", name)[1], re.search(r"--case-(\d+)--", name)[1]
        if task not in skill or case not in {"001", "002", "003", "004", "005"}:
            continue
        check = json.loads(result.read_text(encoding="utf-8"))["result"].get("check")
        if not (check and check["correct"]):
            continue
        prompt = json.loads((ROOT / "tasks" / task / "use-cases" / f"{case}.json").read_text(encoding="utf-8"))["prompt"]
        entries = json.loads((result.parent / "transcript.json").read_text(encoding="utf-8"))["entries"]
        workspace = str(result.parent / "workspace")
        calls = {entry.get("tool_call_id"): entry for entry in entries if entry["type"] == "assistant_tool_call"}
        failed = {entry.get("tool_call_id") for entry in entries if entry["type"] == "tool_result"
                  and re.search(r"Traceback|Error:", json.dumps(entry["content"]))}
        ran = []
        for call_id, call in calls.items():
            if call_id in failed or not isinstance(call["content"].get("arguments"), dict):
                continue
            ran += [script for script in scripts(call["content"]["arguments"], workspace) if script not in ran]
        if ran:
            program = "\n\n# --- next step ---\n\n".join(ran)
            found.append({"skill": skill[task], "task": task, "case": case, "run": name, "prompt": prompt, "script": program})
    return found


def deduplicate(items):
    """Group near-duplicate scripts of a skill by MinHash + LSH and keep one per group."""
    signatures = [signature(shingles(structure(item["script"]), 5)) for item in items]
    parent = list(range(len(items)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    buckets = defaultdict(list)
    for i, sig in enumerate(signatures):
        for band in range(BANDS):
            buckets[(items[i]["skill"], band, tuple(sig[band * ROWS:(band + 1) * ROWS]))].append(i)
    candidates = {(a, b) for members in buckets.values() for x, a in enumerate(members) for b in members[x + 1:]}
    for a, b in sorted(candidates):
        if similarity(signatures[a], signatures[b]) >= SAME:
            parent[root(a)] = root(b)
    groups = defaultdict(list)
    for i in range(len(items)):
        groups[root(i)].append(i)
    library = []
    for members in sorted(groups.values()):
        best = min(members, key=lambda i: (len(items[i]["script"]), i))
        item = items[best]
        library.append({"skill": item["skill"], "task": item["task"], "request": item["prompt"], "script": item["script"],
                        "runs": len({items[i]["run"] for i in members}), "scripts_merged": len(members),
                        "request_signature": signature(shingles(item["prompt"], 2))})
    return library, len(candidates)


if __name__ == "__main__":
    items = harvest()
    library, candidates = deduplicate(items)
    library.sort(key=lambda entry: (entry["skill"], -entry["runs"], entry["script"]))
    skills = {path.parent.name: path.read_text(encoding="utf-8") for task in TASKS for path in (ROOT / "tasks" / task / "skill").glob("*/SKILL.md")}
    lines = ",\n".join(json.dumps(entry, ensure_ascii=False) for entry in library)
    (HERE / "library.json").write_text(f'{{"k": {K}, "skills": {json.dumps(skills, ensure_ascii=False)},\n"entries": [\n{lines}\n]}}\n', encoding="utf-8")
    pairs = len(items) * (len(items) - 1) // 2
    print(f"{len(items)} verified programs from {len({i['run'] for i in items})} runs -> {len(library)} library entries "
          f"({candidates} LSH candidate pairs checked instead of {pairs})", file=sys.stderr)
    for skill in sorted({entry["skill"] for entry in library}):
        print(f"  {skill}: {sum(e['skill'] == skill for e in library)} entries", file=sys.stderr)
