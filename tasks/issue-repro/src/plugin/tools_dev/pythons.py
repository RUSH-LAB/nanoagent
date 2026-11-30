"""Step 2: the CPython builds instance environments run on. For each minor version the recipes use,
download the python-build-standalone build uv itself installs (releases.astral.sh, no redirect) for
every platform, hash it, and write src/plugin/data/pythons.json. The builds stay cached in
build/pythons/ (the oracle unpacks them from there)."""

from __future__ import annotations

import hashlib
import sys
import urllib.request

from plugin import upstream
from plugin.tools_dev.shared import BUILD, DATA, PLATFORMS, log, write_json

BASE = "https://releases.astral.sh/github/python-build-standalone/releases/download"
# The newest build of each minor version uv 0.12.22 offers (uv python list --all-versions).
BUILDS = {"3.8": ("20241002", "3.8.20"), "3.9": ("20251031", "3.9.25"), "3.10": ("20261001", "3.10.22"), "3.11": ("20261001", "3.11.17"), "3.12": ("20261001", "3.12.15")}


def url_of(release: str, version: str, triple: str) -> str:
    return f"{BASE}/{release}/cpython-{version}%2B{release}-{triple}-install_only_stripped.tar.gz"


def main() -> int:
    cache = BUILD / "pythons"
    cache.mkdir(parents=True, exist_ok=True)
    data = {}
    for minor, (release, version) in BUILDS.items():
        builds = {}
        for platform, triple in PLATFORMS.items():
            url = url_of(release, version, triple)
            target = cache / url.rsplit("/", 1)[1].replace("%2B", "+")
            if not target.is_file():
                log(f"downloading {target.name}")
                request = urllib.request.Request(url, headers={"User-Agent": upstream.USER_AGENT})
                with urllib.request.urlopen(request, timeout=300) as response:
                    target.write_bytes(response.read())
            body = target.read_bytes()
            builds[platform] = {"url": url, "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)}
        data[minor] = {"version": version, "release": release, "builds": builds}
    write_json(DATA / "pythons.json", data)
    log(f"wrote {DATA / 'pythons.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
