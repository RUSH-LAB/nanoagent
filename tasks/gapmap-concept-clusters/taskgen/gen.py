"""Writes gapmap-concept-clusters' five cases: the student's graphs as the researcher's concept list and GapMap's
similar-pairs CSV export, the verifiers, and checks that every plausible misreading changes some case:
python3 gen.py <repo>"""

import csv
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
DATA = REPO / "submissions/gapmap-concept-clusters/src/plugin/data"
TASK = REPO / "tasks/gapmap-concept-clusters"
sys.path.insert(0, str(TASK / "verifiers"))
import graph  # noqa: E402

CASES = {
    "001": ("small", 80,
            "I've got these deep learning concepts: {concepts}. GapMap's similar pairs for them are attached. Can you "
            "group them into clusters using a similarity cutoff of 80?"),
    "002": ("standard", 85,
            "My NLP topics from the survey are {concepts}, and GapMap's pair scores export is attached. I want clusters "
            "at a threshold of 85 so I can organize the related work section."),
    "003": ("edge-cases", 85,
            "cluster these concepts for me, threshold 85: {concepts}. the gapmap pairs are attached"),
    "004": ("robot-perception", 70,
            "I'm writing the background chapter of my thesis on robot perception and want fairly broad groups for "
            "these concepts: {concepts}. GapMap's similarity export is attached. What clusters do I get with a cutoff "
            "of 70?"),
    "005": ("public-health", 60,
            "For our scoping review my supervisor wants the topics grouped by GapMap's similarity, keeping any pair "
            "at 60 or more. The topics are {concepts}, and the export is attached. How do they cluster?"),
}

# The graphs of 004 and 005, written for this task: (concept_a, concept_b, similarity) in the export's order.
INLINE = {
    "robot-perception": [
        ("slam", "visual odometry", 88), ("visual odometry", "loop closure", 64), ("slam", "loop closure", 91),
        ("loop closure", "bundle adjustment", 70), ("bundle adjustment", "visual odometry", 68),
        ("point cloud registration", "icp", 95), ("icp", "lidar odometry", 77), ("lidar odometry", "slam", 66),
        ("lidar odometry", "point cloud registration", 69), ("semantic segmentation", "instance segmentation", 84),
        ("instance segmentation", "panoptic segmentation", 89), ("semantic segmentation", "panoptic segmentation", 58),
        ("depth estimation", "optical flow", 62), ("optical flow", "visual odometry", 55),
        ("depth estimation", "semantic segmentation", 49), ("sim to real", "domain randomization", 81),
        ("domain randomization", "reinforcement learning", 52), ("imitation learning", "reinforcement learning", 74),
        ("reinforcement learning", "imitation learning", 61), ("imitation learning", "grasp planning", 67),
        ("grasp planning", "grasp planning", 100), ("sim to real", "reinforcement learning", 63),
    ],
    "public-health": [
        ("vaccine hesitancy", "misinformation", 78), ("misinformation", "social media", 83),
        ("vaccine hesitancy", "social media", 57), ("vaccine hesitancy", "trust in science", 60),
        ("trust in science", "health literacy", 59), ("health literacy", "misinformation", 54),
        ("covid", "long covid", 72), ("long covid", "post viral fatigue", 86), ("covid", "post viral fatigue", 48),
        ("covid", "vaccine hesitancy", 58), ("loneliness", "mental health", 65), ("telehealth", "rural access", 61),
        ("rural access", "telehealth", 66), ("telehealth", "mental health", 52), ("air pollution", "asthma", 59),
        ("mental health", "loneliness", 41), ("asthma", "air pollution", 64), ("health literacy", "health literacy", 100),
        ("social media", "loneliness", 46),
    ],
}


def load(dataset):
    """{"concepts": sorted list, "edges": [{a, b, score}]}: an inline graph, or the student's graph.json."""
    if dataset in INLINE:
        rows = INLINE[dataset]
        concepts = sorted({end for a, b, _ in rows for end in (a, b)})
        return {"concepts": concepts, "edges": [{"a": a, "b": b, "score": s} for a, b, s in rows]}
    return json.loads((DATA / dataset / "graph.json").read_text(encoding="utf-8"))

VERIFIER = '''"""Use case {n} of gapmap-concept-clusters: the {dataset} graph."""

from graph import check_clusters, cluster_lines

CONCEPTS = {concepts!r}  # the concepts the researcher lists
THRESHOLD = {threshold}  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("{n}", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
'''

for n, (dataset, threshold, prompt) in CASES.items():
    g = load(dataset)
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "similar_pairs.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["concept_a", "concept_b", "similarity"])
        writer.writerows([e["a"], e["b"], e["score"]] for e in g["edges"])
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, dataset=dataset, concepts=g["concepts"], threshold=threshold), encoding="utf-8")
    listed = ", ".join(g["concepts"][:-1]) + " and " + g["concepts"][-1]
    case = {"prompt": prompt.format(concepts=listed), "verifier": f"verifiers/verifier_{n}.py",
            "files": {"similar_pairs.csv": f"use-cases/files/{n}/similar_pairs.csv"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")


def components(concepts, links):
    groups = {c: {c} for c in concepts}
    for a, b in links:
        if groups[a] is not groups[b]:
            merged = groups[a] | groups[b]
            for c in merged:
                groups[c] = merged
    return {frozenset(g) for g in groups.values()}


def misread(concepts, edges, t, *, strict=False, every_listing=False, last_listing=False, no_chain=False,
            drop_singletons=False):
    by_pair = {}
    for e in edges:
        if e["a"] != e["b"]:
            by_pair.setdefault(frozenset((e["a"], e["b"])), []).append(e["score"])
    ok = (lambda s: s > t) if strict else (lambda s: s >= t)
    links = []
    for pair, scores in by_pair.items():
        keep = all(map(ok, scores)) if every_listing else ok(scores[-1]) if last_listing else any(map(ok, scores))
        if keep:
            links.append(tuple(pair))
    if no_chain:  # a cluster only of concepts all linked directly to each other, greedily from the first
        adj = {c: set() for c in concepts}
        for a, b in links:
            adj[a].add(b)
            adj[b].add(a)
        left, out = sorted(concepts), set()
        while left:
            group = [left.pop(0)]
            for c in list(left):
                if all(c in adj[g] for g in group):
                    group.append(c)
                    left.remove(c)
            out.add(frozenset(group))
    else:
        out = components(concepts, links)
    if drop_singletons:
        out = {g for g in out if len(g) > 1}
    return out


MISTAKES = {"a score equal to the cutoff dropped": {"strict": True},
            "a pair listed twice needs both listings": {"every_listing": True},
            "a pair listed twice uses its last listing": {"last_listing": True},
            "no chaining: only directly linked groups": {"no_chain": True},
            "concepts with no link left out": {"drop_singletons": True}}
bad = False
for n, (dataset, t, _) in CASES.items():
    listed = load(dataset)["concepts"]
    concepts, edges = graph.read_graph(n, listed)
    expected = graph.cluster_lines(n, listed, t)
    assert {frozenset(line.split(", ")) for line in expected} == misread(concepts, edges, t), n
    print(n, t, expected)
for mistake, kw in MISTAKES.items():
    changed = []
    for n, (dataset, t, _) in CASES.items():
        listed = load(dataset)["concepts"]
        concepts, edges = graph.read_graph(n, listed)
        if misread(concepts, edges, t, **kw) != misread(concepts, edges, t):
            changed.append(n)
    print(f"{mistake:44} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
