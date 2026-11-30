"""The real gold standard, downloaded: run with NANOAGENT_NETWORK=1."""

from __future__ import annotations

import hashlib
import os
import urllib.request
from collections import Counter

import pytest

from plugin import wdc

pytestmark = [
    pytest.mark.network,
    pytest.mark.skipif(os.environ.get("NANOAGENT_NETWORK") != "1", reason="set NANOAGENT_NETWORK=1 to download"),
]


def test_the_pinned_file_downloads_and_cuts_into_390_batches() -> None:
    digest, batches = wdc.load()
    assert digest == wdc.SOURCE_SHA256
    assert len(batches) == wdc.BATCHES == 390
    assert Counter(sum(record.same for record in batch) for batch in batches) == {2: 130, 3: 130, 4: 130}
    ids = [record.pair_id for batch in batches for record in batch]
    assert len(ids) == len(set(ids)) == 3900


def test_the_mirror_serves_the_pinned_file() -> None:
    request = urllib.request.Request(wdc.MIRROR_URL, headers={"User-Agent": "nanoagent-product-match"})
    with urllib.request.urlopen(request, timeout=wdc.TIMEOUT) as response:
        assert hashlib.sha256(response.read()).hexdigest() == wdc.SOURCE_SHA256
