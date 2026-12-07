import json
import sys
from pathlib import Path

T = Path(sys.argv[1])
OUT = Path(sys.argv[2])
sys.path.insert(0, str(T / "verifiers"))
import bibcheck  # noqa: E402

for case in ["001", "002", "003", "004", "005"]:
    got = bibcheck.case_verdicts(case)
    labels = json.loads((OUT / f"labels_{case}.json").read_text())
    bad = [(lab, g) for lab, g in zip(labels, got) if f"{lab[0]}: {lab[1]}" != g]
    n_real = sum(g.endswith(": real") for g in got)
    n_ref = len(bibcheck.read_bib(T / "use-cases/files" / case / "reference.bib"))
    print(case, len(got), "keys", n_real, "real; ref", n_ref, "same length", len(labels) == len(got), "mismatch", bad[:6])
