"""An MCP server with one tool, find_skill: MinHash LSH retrieval of the installed skill that matches a request.
Standard library only.

At startup it reads every installed SKILL.md (the harness's skill folders under $HOME) and indexes each skill by
the set of words of its name and description. Each set gets a MinHash signature of NUM_HASHES values, and the
signature is cut into BANDS bands of ROWS rows; each band is hashed into a bucket. A query (the user's request) is
signed the same way; the skills sharing at least one bucket with it are the candidates, and only they are compared
with the query, by the exact Jaccard similarity of the two word sets (the usual LSH pattern: hashing proposes,
an exact check on the few candidates decides). If no skill shares a bucket, it falls back to comparing every skill.
Only the best skill's SKILL.md is returned, so the model reads one skill, not the whole library.

MCP over stdio is JSON-RPC 2.0, one message per line (as in the course's calc example).
"""

import hashlib
import json
import os
import re
import sys
from pathlib import Path

NUM_HASHES = 256
ROWS = 2
BANDS = NUM_HASHES // ROWS  # 128 bands of 2 rows: a pair with Jaccard s becomes a candidate with probability 1-(1-s^2)^128
PRIME = (1 << 61) - 1
SEED = 580
SKILL_DIRS = (".claude/skills", ".agents/skills", ".pi/agent/skills", ".hermes/skills")
STOP = set(
    "a an and are as at be but by can do does for from has have how i if in into is it its me my of on or our please "
    "so that the their them then there these they this to us was we what when which who will with would you your".split()
)


def words(text: str) -> set[str]:
    """The text's word set: lowercase letters and digits, stopwords dropped, a final plural s stripped."""
    out = set()
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOP or len(word) < 2:
            continue
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        out.add(word)
    return out


def _coefficients() -> list[tuple[int, int]]:
    """NUM_HASHES fixed hash functions h(x) = (a x + b) mod PRIME, from a seed, so every run builds the same index."""
    out = []
    for i in range(NUM_HASHES):
        digest = hashlib.sha256(f"{SEED}:{i}".encode()).digest()
        out.append((int.from_bytes(digest[:8], "big") % (PRIME - 1) + 1, int.from_bytes(digest[8:16], "big") % PRIME))
    return out


COEFFICIENTS = _coefficients()


def _base(word: str) -> int:
    return int.from_bytes(hashlib.blake2b(word.encode(), digest_size=8).digest(), "big")


def signature(items: set[str]) -> list[int]:
    """The MinHash signature: for each hash function, the smallest hash over the set."""
    bases = [_base(word) for word in items] or [0]
    return [min((a * x + b) % PRIME for x in bases) for a, b in COEFFICIENTS]


def bands(sig: list[int]) -> list[tuple[int, tuple[int, ...]]]:
    return [(band, tuple(sig[band * ROWS:(band + 1) * ROWS])) for band in range(BANDS)]


def estimate(one: list[int], two: list[int]) -> float:
    return sum(x == y for x, y in zip(one, two)) / NUM_HASHES


def front_matter(text: str) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---", text, re.S)
    fields = {}
    for line in (match.group(1).splitlines() if match else []):
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class Index:
    """A MinHash LSH index of skills: {name: (path, text, signature, word set)} and buckets {(band, rows): [names]}."""

    def __init__(self, skills: dict[str, tuple[Path, str]]) -> None:
        self.skills, self.buckets = {}, {}
        for name, (path, text) in skills.items():
            meta = front_matter(text)
            items = words(f"{meta.get('name', name)} {meta.get('description', '')}".replace("-", " "))
            sig = signature(items)
            self.skills[name] = (path, text, sig, items)
            for key in bands(sig):
                self.buckets.setdefault(key, []).append(name)

    def candidates(self, query: str) -> tuple[list[int], set[str]]:
        sig = signature(words(query))
        return sig, {name for key in bands(sig) for name in self.buckets.get(key, ())}

    def search(self, query: str, top: int = 3) -> tuple[list[tuple[str, float]], bool]:
        """The best skills by exact Jaccard among the LSH candidates, and whether it had to fall back to every skill."""
        sig, found = self.candidates(query)
        fallback = not found
        items = words(query)
        pool = self.skills if fallback else found
        scored = [(name, len(items & self.skills[name][3]) / max(1, len(items | self.skills[name][3]))) for name in pool]
        return sorted(scored, key=lambda item: (-item[1], item[0]))[:top], fallback


def installed(home: Path) -> dict[str, tuple[Path, str]]:
    found = {}
    for folder in SKILL_DIRS:
        for path in sorted((home / folder).glob("*/SKILL.md")):
            found.setdefault(path.parent.name, (path, path.read_text(encoding="utf-8")))
    return found


TOOL = {
    "name": "find_skill",
    "description": (
        "Find the installed skill whose instructions match a request, and return those instructions (its SKILL.md). "
        "Call it first, with the user's request as query, and follow the instructions it returns, including their "
        "Output format."
    ),
    "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
}


def call(index: Index, query: str) -> tuple[str, bool]:
    if not index.skills:
        return "No skills are installed.", True
    found, _ = index.search(query, top=1)
    name, score = found[0]
    path, text = index.skills[name][:2]
    return f"Skill {name} (match {score:.2f}), from {path}:\n\n{text}", False


def answer(index: Index, request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "skills", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "find_skill":
        text, failed = call(index, str(params.get("arguments", {}).get("query", "")))
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


def main() -> None:
    index = Index(installed(Path(os.environ.get("HOME") or Path.home())))
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        try:
            reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(index, request)}
        except LookupError as error:
            reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
