"""Compare verifiers/facts/NNN.json with the earlier design fetch c/fN.json (same queries, ~1h apart)."""
from pathlib import Path
import json

F = str(Path(__file__).resolve().parents[1] / "verifiers/facts") + "/"
for n in "12345":
    new = {r["id"]: r for r in json.load(open(F + f"00{n}.json"))}
    old = {r["id"]: r for r in json.load(open(f"c/f{n}.json"))}
    diff = [i for i in new.keys() & old.keys() if new[i] != old[i]]
    print(n, len(new), len(old), "only new", sorted(new.keys() - old.keys())[:5], "only old", sorted(old.keys() - new.keys())[:5], "changed", diff[:5])
