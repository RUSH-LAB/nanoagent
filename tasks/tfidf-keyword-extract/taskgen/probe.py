"""Which papers make the rare mistakes matter: substring-only topic tags, NFKC-changed tokens, repeated digit tokens,
stopwords that only match after stemming. Run from the worktree."""
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

data = json.loads(Path("submissions/tfidf-keyword-extract/src/plugin/data/acl-small.json").read_text())
C, P = data["concepts"], data["papers"]
names = [set(C[i] for i in p["concepts"]) for p in P]
sub = Counter()
for tags in names:
    for c in C:
        if c not in tags and any(c in t for t in tags):
            sub[c] += 1
print("substring-only tags:", sub.most_common(8))
STEMSTOP = {"does", "always", "perhaps", "ourselves", "themselves", "whereas", "yourselves"}
for i, p in enumerate(P):
    a = p["abstract"]
    raw = re.sub(r"[^a-z0-9]", " ", a.lower()).split()
    nf = re.sub(r"[^a-z0-9]", " ", unicodedata.normalize("NFKC", a).lower()).split()
    digits = Counter(t for t in nf if t.isdigit() and len(t) >= 3)
    stems = Counter(t for t in nf if t in STEMSTOP)
    if raw != nf:
        print("NFKC", i, p["id"], p["year"], sorted(set(nf) - set(raw))[:6], sorted(names[i])[:4])
    if digits and max(digits.values()) >= 3:
        print("DIG", i, p["id"], p["year"], digits.most_common(2), sorted(names[i])[:4])
    if stems and max(stems.values()) >= 2:
        print("STOP", i, p["id"], p["year"], stems.most_common(2), sorted(names[i])[:4])
