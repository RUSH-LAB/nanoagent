"""Try candidate cases for one mistake without writing files: python trial.py (run from the worktree)."""
import random
from pathlib import Path

src = (Path(__file__).parent / "gen.py").read_text()
head = src.split("for old in (OUT")[0]
ns = {"__name__": "trial"}
exec(compile(head, "gen.py", "exec"), ns)
tail = src[src.index("def answer("):src.index("for n in CASES:\n    assert")]
ns["lists"] = {}
ns["STOP"] = __import__("importlib").import_module("rule").STOPWORDS
exec(compile(tail, "gen.py", "exec"), ns)
P, CASES, answer, lists = ns["PAPERS"], ns["CASES"], ns["answer"], ns["lists"]
for must, topic, years in [(1399, "discourse parsing", (2019, 2019)), (1399, "distant supervision", (2019, 2019)),
                           (1586, "commonsense reasoning", (2019, 2019)), (865, "machine translation evaluation", (2018, 2018)),
                           (2426, "information retrieval", (2019, 2019)), (372, "question generation", (2018, 2018)),
                           (372, "evaluation metrics", (2018, 2018))]:
    for seed in (37, 59, 71):
        lists["T"] = [P[i] for i in sorted(set(random.Random(seed).sample(range(len(P)), 600)) | {must})]
        for k in (10, 15, 20, 25, 30):
            CASES["T"] = (seed, 600, topic, *years, k, "")
            base = answer("T")
            if answer("T", "stopwords-before-stem") != base:
                print("HIT", must, topic, years, seed, k, base[0])
                break
