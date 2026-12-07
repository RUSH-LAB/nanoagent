"""Writes tasks/vc-query-evaluator: python3 gen.py <repo>. Each case attaches the student's 40-company YC snapshot
(src/plugin/data/companies.json) as the analyst's directory export, companies.csv, and asks for one company's peers
by batch, location or industry, sometimes kept to one industry tag. The verifier recomputes them with peers.py; this
script checks it against the student's own graph rule and that each plausible mistake changes some case."""

import csv
import json
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/vc-query-evaluator"
OUT = REPO / "tasks/vc-query-evaluator"
HERE = Path(__file__).resolve().parent
DATA = json.loads((STUDENT / "src/plugin/data/companies.json").read_text())
RELATION = {"batch": "IN_BATCH", "location": "LOCATED_IN", "industry": "IN_INDUSTRY"}

CASES = {
    "001": {"start": "Instacart", "relation": "batch", "tag": "",
            "prompt": "I'm putting together a slide on Instacart's YC cohort. Using the YC company export I've "
                      "attached, which other companies went through the same batch?"},
    "002": {"start": "Pardes Biosciences", "relation": "industry", "tag": "",
            "prompt": "We're looking at Pardes Biosciences. From the attached list of YC companies, which others "
                      "share an industry with them, and which industries do they share?"},
    "003": {"start": "Amplitude", "relation": "industry", "tag": "Analytics",
            "prompt": "For a comp set on Amplitude, I want the companies in the attached YC export that share an "
                      "industry with Amplitude, but only the ones tagged Analytics. List what each one shares with "
                      "Amplitude."},
    "004": {"start": "Twitch", "relation": "location", "tag": "Fintech",
            "prompt": "Which companies in the attached YC list are based in the same place as Twitch and are tagged "
                      "Fintech? Our partner wants to meet fintech founders near them."},
    "005": {"start": "Matterport", "relation": "industry", "tag": "Food and Beverage",
            "prompt": "Odd one, but our associate thinks Matterport's 3D scans could work for restaurants. In the "
                      "attached YC export, which companies share an industry with Matterport and are tagged Food and "
                      "Beverage? Say which industries each shares with Matterport."},
}

VERIFIER = '''"""Verifier for vc-query-evaluator case {n}: {start}'s peers by {relation}{tagged} (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("{n}", "{start}", "{relation}", "{tag}")


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "peers.py", OUT / "verifiers/peers.py")
sys.path[:0] = [str(OUT / "verifiers"), str(STUDENT)]
import peers  # noqa: E402
from verifier.rules import peers as student, slugify  # noqa: E402

EDGES = [(f"company:{c['slug']}", "IN_BATCH", f"batch:{slugify(c['batch'])}") for c in DATA] + [
    (f"company:{c['slug']}", "LOCATED_IN", f"location:{slugify(c['location'])}") for c in DATA] + [
    (f"company:{c['slug']}", "IN_INDUSTRY", f"industry:{slugify(tag)}") for c in DATA for tag in c["industries"]]
SLUG = {c["name"]: c["slug"] for c in DATA}

for n, spec in CASES.items():
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    with open(folder / "companies.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Name", "Batch", "Location", "Industries", "Tagline"])
        writer.writerows([c["name"], c["batch"], c["location"], "; ".join(c["industries"]), c["tagline"].strip()] for c in DATA)
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"companies.csv": f"use-cases/files/{n}/companies.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tagged = f", tagged {spec['tag']}" if spec["tag"] else ""
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, tagged=tagged, **spec), encoding="utf-8")
    got = peers.peers(n, spec["start"], spec["relation"], spec["tag"])
    want = student(f"company:{SLUG[spec['start']]}", RELATION[spec["relation"]], spec["tag"], EDGES)
    assert {f"company:{SLUG[name]}": [slugify(v) for v in shared] for name, shared in got.items()} == {
        peer: [node.split(":", 1)[1] for node in nodes] for peer, nodes in want.items()}, n
    print(n, peers.answer(n, spec["start"], spec["relation"], spec["tag"]))


def wrong(n, spec, *, keep_self=False, tag_in_shared=False, filter_shared=False, first_only=False):
    """The answer under one plausible mistake."""
    rows = peers.companies(n)
    start, relation, tag = spec["start"], spec["relation"], spec["tag"]
    hubs = rows[start][relation][:1] if first_only else rows[start][relation]
    found = {}
    for name, row in rows.items():
        if name == start and not keep_self:
            continue
        shared = sorted(set(hubs) & set(row[relation]))
        if tag_in_shared and tag and tag in row["industry"]:
            shared = sorted(set(shared) | {tag})
        if shared and (not tag or (tag in shared if filter_shared else tag in row["industry"])):
            found[name] = shared
    return sorted([f"{k}: {'; '.join(v)}" for k, v in found.items()] + [f"Total: {len(found)}"])


for mistake in ["keep_self", "tag_in_shared", "filter_shared", "first_only"]:
    changed = [n for n, spec in CASES.items()
               if wrong(n, spec, **{mistake: True}) != sorted(peers.answer(n, spec["start"], spec["relation"], spec["tag"]))]
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
