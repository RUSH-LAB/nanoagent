import sys
from decimal import Decimal
from importlib import import_module
from pathlib import Path

from PIL import Image

sys.path.insert(0, sys.argv[1])
for i in range(1, 6):
    m = import_module(f"verifier_00{i}")
    n = [int(d) for d in m.DIGITS]
    print(i, m.EXPECTED[-1], len(n), sum(n), Decimal(sum(n)) / len(n))
im = Image.open(Path(sys.argv[1]).parent / "use-cases/files/001/day_01.png")
print(im.mode, im.size)
