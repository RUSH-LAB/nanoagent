"""Writes the starting files of archive-manifest-builder's five cases.

    python3 gen.py <repo root>
"""

import hashlib
import shutil
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/archive-manifest-builder/use-cases/files"


def png(seed: int) -> bytes:
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    rows = b"".join(b"\x00" + bytes((seed * 37 + x * 11 + y * 5) % 256 for x in range(8)) for y in range(8))
    header = struct.pack(">IIBBBBB", 8, 8, 8, 0, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def blob(name: str, size: int) -> bytes:
    out = b""
    counter = 0
    while len(out) < size:
        out += hashlib.sha256(f"{name}:{counter}".encode()).digest()
        counter += 1
    return out[:size]


CASES = {
    "001/tidewatch": {
        "archive-rules": "# What goes into the source archive we send out\ninclude *.md\ninclude pyproject.toml\ninclude src/**\ninclude docs/*.md\n\nexclude **/__pycache__/**\nexclude **/*.pyc\n",
        "README.md": "# tidewatch\n\nReads tide gauge exports and flags readings outside the expected band.\n\n    pip install tidewatch\n",
        "CHANGELOG.md": "# Changelog\r\n\r\n## 0.3.0\r\n\r\n- Gauges with gaps longer than six hours are reported, not interpolated.\r\n\r\n## 0.2.1\r\n\r\n- Fix the timezone of NOAA exports.\r\n",
        "LICENSE": "MIT License\n\nCopyright (c) 2026 The tidewatch authors\n",
        "pyproject.toml": '[project]\nname = "tidewatch"\nversion = "0.3.0"\nrequires-python = ">=3.11"\ndependencies = ["numpy>=2"]\n',
        ".gitignore": "__pycache__/\n*.pyc\n.venv/\n",
        "src/tidewatch/__init__.py": '"""Tide gauge checks."""\n\n__version__ = "0.3.0"\n',
        "src/tidewatch/gauge.py": "import numpy as np\n\n\ndef outside_band(levels, low, high):\n    levels = np.asarray(levels)\n    return np.flatnonzero((levels < low) | (levels > high))\n",
        "src/tidewatch/__pycache__/gauge.cpython-313.pyc": blob("gauge.pyc", 412),
        "src/tidewatch/io/csvread.py": "import csv\n\n\ndef read_levels(path):\n    with open(path, newline='') as handle:\n        return [float(row['level_m']) for row in csv.DictReader(handle)]\n",
        "src/tidewatch/io/README.md": "Readers for the gauge export formats we have seen.\n",
        "docs/index.md": "# tidewatch docs\n\nStart with [usage](usage.md).\n",
        "docs/usage.md": "# Usage\n\n    tidewatch check export.csv --low 0.2 --high 3.1\n",
        "docs/api/gauge.md": "# tidewatch.gauge\n\n`outside_band(levels, low, high)` returns the indexes of readings outside the band.\n",
        "docs/img/logo.png": png(1),
        "tests/test_gauge.py": "from tidewatch.gauge import outside_band\n\n\ndef test_band():\n    assert list(outside_band([0.1, 1.0, 3.5], 0.2, 3.1)) == [0, 2]\n",
        "notes/todo.md": "- support UHSLC exports\n- plot command\n",
    },
    "002/field-notes": {
        "archive-rules": "exclude **/.DS_Store\nexclude drafts/**\nexclude *.log\n",
        ".editorconfig": "root = true\n\n[*.md]\nindent_style = space\nmax_line_length = 80\n",
        ".github/workflows/build.yml": "name: build\non: push\njobs:\n  book:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - run: mdbook build\n",
        ".DS_Store": blob("ds-root", 6148),
        "book.toml": '[book]\ntitle = "Field Notes from the Lower Volta"\nauthors = ["A. Mensah"]\n',
        "chapters/.DS_Store": blob("ds-chapters", 6148),
        "chapters/01-arrival.md": "# Arrival\n\nThe ferry at Ada left an hour late, which everyone told me was early.\n",
        "chapters/02-river.md": "# The river\n\nBy the third week I could tell the fishing canoes apart by their flags.\n",
        "chapters/03-harmattan.md": "# Harmattan\n\nDust settled on everything, including, eventually, my patience.\n",
        "drafts/02-river-v1.md": "# The river (first try)\n\nToo long. Cut the part about the bridge.\n",
        "drafts/ideas.txt": "a chapter on the market women of Sogakope\n",
        "build.log": "2026-11-30 21:04 mdbook build: 3 chapters, 0 warnings\n",
        "logs/build.log": "2026-11-02 18:11 mdbook build: 2 chapters, 1 warning\n",
        "images/map.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80"><path d="M10 70 C40 10, 80 10, 110 70" stroke="#2a6" fill="none"/></svg>\n',
        "images/canoes.png": png(2),
    },
    "003/soil-survey": {
        "archive-rules": "# Deposit for the data repository\ninclude README\ninclude **/*.csv\ninclude data-raw/**\ninclude scripts/*.R\nexclude **/tmp_*\n",
        "README": "Soil survey of the Brazos floodplain, 2025 field season.\r\nSee data/ for cleaned tables and data-raw/ for the field sheets.\r\n",
        "readme-notes.txt": "remember to cite the county soil map\n",
        "Summary.csv": "site,ph,organic_pct\r\nA,6.8,2.1\r\nB,7.2,1.4\r\n",
        "summary_by_depth.csv": "depth_cm,ph\n0,6.9\n15,7.0\n30,7.3\n",
        "data/site-A.csv": "sample,depth_cm,ph\nA1,0,6.7\nA2,15,6.8\n",
        "data/site_b.csv": "sample,depth_cm,ph\nB1,0,7.1\nB2,15,7.3\n",
        "data/tmp_merge.csv": "half-finished merge, do not use\n",
        "data/codebook.txt": "ph: measured in 1:1 water\n",
        "data-raw/field_sheets.xlsx": blob("field_sheets.xlsx", 2311),
        "data-raw/plots/plot-1.txt": "plot 1, 30 m transect, sandy loam\n",
        "data-raw/plots/tmp_scan.txt": "scanner test page\n",
        "scripts/clean.R": "library(readr)\nsites <- read_csv('data-raw/plots.csv')\n",
        "scripts/Plot.R": "library(ggplot2)\n",
        "scripts/old/clean_v1.R": "# superseded by clean.R\n",
        "scripts/tmp_scratch.R": "x <- 1\n",
    },
    "004/paper": {
        "archive-rules": "include main.tex\ninclude references.bib\ninclude sections/*.tex\ninclude figures/fig?.pdf\nexclude sections/*-old.tex\n",
        "main.tex": "\\documentclass{article}\n\\begin{document}\n\\input{sections/intro}\n\\input{sections/method}\n\\bibliography{references}\n\\end{document}\n",
        "main.aux": "\\relax\n",
        "main.log": "This is pdfTeX, Version 3.141592653\n",
        "main.pdf": blob("main.pdf", 5120),
        "references.bib": "@article{lee2024,\n  title = {Sediment transport in braided rivers},\n  author = {Lee, J.},\n  year = {2024}\n}\n",
        "sections/intro.tex": "\\section{Introduction}\nBraided rivers move.\n",
        "sections/method.tex": "\\section{Method}\nWe measured them.\n",
        "sections/method-old.tex": "\\section{Method}\nWe guessed.\n",
        "sections/appendix/proofs.tex": "\\section{Proofs}\n",
        "figures/fig1.pdf": blob("fig1.pdf", 1800),
        "figures/fig2.pdf": blob("fig2.pdf", 2048),
        "figures/figS.pdf": blob("figS.pdf", 950),
        "figures/fig10.pdf": blob("fig10.pdf", 1333),
        "figures/fig1-draft.pdf": blob("fig1-draft.pdf", 1700),
        "figures/fig3.png": png(3),
    },
    "005/shopfront": {
        "archive-rules": "include package.json\ninclude src/**\ninclude public/**\nexclude **/*.test.js\nexclude public/uploads/**\ninclude public/uploads/README.txt\n",
        "package.json": '{\n  "name": "shopfront",\n  "version": "2.4.1",\n  "scripts": {"start": "node src/index.js"}\n}\n',
        "package-lock.json": '{\n  "name": "shopfront",\n  "lockfileVersion": 3\n}\n',
        ".env.example": "STRIPE_KEY=\n",
        "src/index.js": "const { cart } = require('./cart/cart');\nconsole.log(cart([]));\n",
        "src/cart/cart.js": "exports.cart = (items) => items.reduce((sum, item) => sum + item.price, 0);\n",
        "src/cart/cart.test.js": "test('empty', () => expect(require('./cart').cart([])).toBe(0));\n",
        "src/cart/__snapshots__/cart.test.js.snap": "exports[`empty 1`] = `0`;\n",
        "src/lib/money/format.js": "exports.format = (cents) => (cents / 100).toFixed(2);\n",
        "public/index.html": '<!doctype html>\n<title>Shopfront</title>\n<script src="/app.js"></script>\n',
        "public/favicon.png": png(4),
        "public/uploads/README.txt": "Customer uploads land here.\n",
        "public/uploads/u-1042.jpg": blob("u-1042.jpg", 3071),
        "node_modules/left-pad/index.js": "module.exports = (s, n) => s.padStart(n);\n",
    },
}

shutil.rmtree(ROOT, ignore_errors=True)
for top, files in CASES.items():
    for name, content in files.items():
        path = ROOT / top / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
