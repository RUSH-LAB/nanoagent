"""Writes path-probe's files: each case's topology.csv, the network documentation's export of its links and their
OSPF costs (the submission's maps, the nodes named as routers and the costs scaled to OSPF metrics), and the
verifier's maps.py (the submission's search, over the map it is given).

    python3 gen.py <repo root>
"""

import csv
import io
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
PLUGIN = REPO / "submissions/path-probe/src/plugin"
T = REPO / "tasks/path-probe"
sys.path.insert(0, str(REPO / "submissions/path-probe"))
sys.path.insert(0, str(PLUGIN.parent))
from plugin.maps import MAPS  # noqa: E402

from contract import Case  # noqa: E402

NAMES = {
    Case.ORCHARD: {"A": "br-east", "B": "dist-1", "C": "dist-2", "D": "core-1", "E": "core-2", "F": "dc-edge"},
    Case.QUARRY: {"A": "wh-rtr1", "B": "agg-n", "C": "agg-s", "D": "core-1", "E": "dc-edge", "F": "wh-lab"},
    Case.FOUNDRY: {"A": "lab-gw", "B": "core-a", "C": "core-b", "D": "dist-3", "E": "dist-4", "F": "lab-sw2",
                   "G": "inet-edge"},
    Case.HARBOUR: {"A": "site-01", "B": "site-02", "C": "dist-1", "D": "dist-2", "E": "dist-4", "F": "core-1",
                   "G": "core-2", "H": "site-08"},
}
CASES = {"001": Case.ORCHARD, "002": Case.QUARRY, "003": Case.FOUNDRY, "004": Case.HARBOUR, "005": Case.HARBOUR}

for number, case in CASES.items():
    _, _, links = MAPS[case]
    names, ports = NAMES[case], {}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["Side A", "Interface A", "Side B", "Interface B", "OSPF cost"])
    for one, other, cost in links:
        sides = []
        for node in (one, other):
            ports[node] = ports.get(node, 0) + 1
            sides += [names[node], f"Gi0/0/{ports[node] - 1}"]
        writer.writerow([*sides, cost * 10])
    (T / f"use-cases/files/{number}").mkdir(parents=True, exist_ok=True)
    (T / f"use-cases/files/{number}/topology.csv").write_text(out.getvalue(), encoding="utf-8")

# The submission's nodes_of and cheapest, unchanged but for the case type: they read MAPS, which the verifier fills.
source = (PLUGIN / "maps.py").read_text()
body = source[source.index("def nodes_of"):source.index("def links_touching")] + source[source.index("def cheapest"):]
text = ('"""The submission\'s cheapest-route search, over the map put in MAPS."""\n\nfrom __future__ import annotations\n\n'
        "# case -> (start, goal, [(one end, other end, cost), ...]), as the submission keeps its maps.\nMAPS = {}\n\n\n"
        + body.replace("case: Case", "case: str").replace("case.value", "case"))
(T / "verifiers").mkdir(parents=True, exist_ok=True)
(T / "verifiers/maps.py").write_text(text)
