import json
import sys

base = sys.argv[1]
for s in sys.argv[2:]:
    d = json.load(open(f"{base}/{s}.json"))
    t = d["trip"]
    print("=====", s, json.dumps({k: v for k, v in t.items() if v not in ("", [], 0, "NONE")}))
    print("REQUEST:", d.get("request"))
    print("WORLD:", json.dumps(d["world"])[:1200])
