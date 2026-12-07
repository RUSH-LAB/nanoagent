"""Cuts the student's contract.py to the types sources.py uses: python3 trim.py <repo>"""

import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
subprocess.run([sys.executable, str(Path(__file__).resolve().parents[3] / "benchmark/taskgen/handbook-template/trim_contract.py"),
                str(REPO / "submissions/catalog-every-source/contract.py"),
                str(REPO / "tasks/catalog-every-source/verifiers/contract.py"), "Source", "SourceFilter"], check=True)
