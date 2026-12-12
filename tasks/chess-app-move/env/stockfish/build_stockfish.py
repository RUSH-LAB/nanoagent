"""Builds Stockfish 11 from its released source, pinned by its SHA-256, into the wheel as the command `stockfish`,
and fails unless the build searches exactly the nodes Stockfish 11 is released with on its benchmark, 5156767, the
signature of a right build on every machine. Needs a C++ compiler, `c++`."""

import hashlib
import io
import re
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface

SOURCE = "https://github.com/official-stockfish/Stockfish/archive/refs/tags/sf_11.tar.gz"
SHA256 = "802261cc601b67bed00c0ef7d21e2125959630f0852a06db9fc9bd74f440b199"
BENCH_NODES = 5156767


class StockfishBuild(BuildHookInterface):
    def initialize(self, version, build_data):
        archive = urllib.request.urlopen(SOURCE, timeout=120).read()
        if hashlib.sha256(archive).hexdigest() != SHA256:
            raise RuntimeError(f"{SOURCE} is not the pinned Stockfish 11 source: its SHA-256 is not {SHA256}")
        self.scratch = Path(tempfile.mkdtemp())
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(self.scratch, filter="data")
        source = self.scratch / "Stockfish-sf_11/src"
        binary = self.scratch / "stockfish"
        files = sorted(str(path) for path in [*source.glob("*.cpp"), source / "syzygy/tbprobe.cpp"])
        subprocess.run(["c++", "-O3", "-std=c++11", "-DNDEBUG", "-DIS_64BIT", "-DNO_PREFETCH", "-pthread", *files, "-o", str(binary)], check=True)
        bench = subprocess.run([str(binary), "bench"], capture_output=True, text=True, check=True)
        nodes = re.search(r"Nodes searched\s*:\s*(\d+)", bench.stderr + bench.stdout)
        if not nodes or int(nodes.group(1)) != BENCH_NODES:
            raise RuntimeError(f"the Stockfish 11 build searched {nodes.group(1) if nodes else 'no'} nodes on its benchmark, not {BENCH_NODES}")
        build_data["pure_python"] = False
        build_data["infer_tag"] = True
        build_data["shared_scripts"][str(binary)] = "stockfish"

    def finalize(self, version, build_data, artifact_path):
        shutil.rmtree(self.scratch)
