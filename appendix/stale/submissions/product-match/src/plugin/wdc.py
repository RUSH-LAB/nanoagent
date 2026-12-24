"""The WDC product-matching gold standard: fetched, checked against its pinned hash, and cut into batches.

The data is the Web Data Commons Training Dataset and Gold Standard for Large-Scale Product Matching,
version 2 (Primpeli, Peeters and Bizer, 2019): 4,398 pairs of product offers from different web
shops, each pair reviewed by hand and labelled same product (1) or not (0). The file is downloaded
from the University of Mannheim on first use and never stored in this repository; its SHA-256 is
pinned, so a changed file stops the plugin instead of silently changing the task.

Batches are fixed by the data alone. Same-product pairs and different-product pairs are each put in
the order of the SHA-256 of their pair id, and batch k takes the next 2 + k % 3 same-product pairs and
the next 8 - k % 3 different ones, so every batch has 10 pairs and 2 to 4 matches. Within a batch the
pairs are ordered by the SHA-256 of their pair id again and numbered p01 to p10.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from functools import cache

SOURCE_URL = (
    "https://data.dws.informatik.uni-mannheim.de/largescaleproductcorpus/data/v2_nonnorm/goldstandards/all_gs.json.gz"
)
# The Internet Archive's copy of the same file (captured 2022-07-12), used only when Mannheim cannot be
# reached; its SHA-256 is the pinned one, and load() checks it whichever source answered.
MIRROR_URL = (
    "https://web.archive.org/web/20220712201723id_/"
    "http://data.dws.informatik.uni-mannheim.de/largescaleproductcorpus/data/v2_nonnorm/goldstandards/all_gs.json.gz"
)
SOURCE_SHA256 = "4adf972cc973e7ce12ab819a682b66f98708e29fa4a088aca11726a0cbd65c1b"
BATCHES = 390
PAIRS_PER_BATCH = 10
DESCRIPTION_CHARS = 300
TIMEOUT = 60.0
# A dropped connection (one in four first real runs met an SSL EOF) is tried again, after 2 s then 5 s.
RETRY_WAITS = (2.0, 5.0)


@dataclass(frozen=True)
class Record:
    pair_id: str
    same: bool
    left: dict[str, str | None]
    right: dict[str, str | None]


def fetch_bytes() -> bytes:
    """The gold standard file as published, from Mannheim or else its mirror, three tries each; raises
    when neither can be reached."""
    for url in (SOURCE_URL, MIRROR_URL):
        request = urllib.request.Request(url, headers={"User-Agent": "nanoagent-product-match"})
        for wait in (*RETRY_WAITS, None):
            try:
                with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                    return response.read()
            except (urllib.error.URLError, OSError):
                if wait is None:
                    if url == MIRROR_URL:
                        raise
                    break
                time.sleep(wait)
    raise AssertionError("unreachable")


def expected_sha256() -> str:
    return SOURCE_SHA256


def clean(value: object) -> str | None:
    """A field as a reader sees it: the schema.org language tags and stray quotes the crawl left in it
    removed, whitespace collapsed; None for a missing or empty field."""
    if value is None:
        return None
    text = str(value)
    text = re.sub(r'"?@[a-z]{2}(?:-[a-z]{2})?\b', " ", text)
    text = text.replace('"', " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def _offer(row: dict, side: str) -> dict[str, str | None]:
    description = clean(row.get(f"description_{side}"))
    if description is not None and len(description) > DESCRIPTION_CHARS:
        description = description[: DESCRIPTION_CHARS - 1].rstrip() + "…"
    return {
        "title": clean(row.get(f"title_{side}")) or "(no title)",
        "brand": clean(row.get(f"brand_{side}")),
        "price": clean(row.get(f"price_{side}")),
        "description": description,
    }


def parse(data: bytes) -> list[Record]:
    """Every pair in the gold standard file, in file order."""
    records = []
    for line in gzip.decompress(data).decode("utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        label = str(row["label"])
        if label not in ("0", "1"):
            raise ValueError(f"pair {row.get('pair_id')!r} has label {label!r}, not 0 or 1")
        records.append(Record(str(row["pair_id"]), label == "1", _offer(row, "left"), _offer(row, "right")))
    return records


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def positives_in(batch: int) -> int:
    return 2 + batch % 3


def cut(records: list[Record], batches: int) -> list[list[Record]]:
    """The first ``batches`` batches, each in slot order."""
    same = sorted((record for record in records if record.same), key=lambda record: sha256_hex(record.pair_id))
    other = sorted((record for record in records if not record.same), key=lambda record: sha256_hex(record.pair_id))
    out, taken_same, taken_other = [], 0, 0
    for batch in range(batches):
        wanted = positives_in(batch)
        chosen = same[taken_same : taken_same + wanted] + other[taken_other : taken_other + PAIRS_PER_BATCH - wanted]
        taken_same, taken_other = taken_same + wanted, taken_other + PAIRS_PER_BATCH - wanted
        if len(chosen) != PAIRS_PER_BATCH:
            raise ValueError(f"the gold standard has too few pairs for batch {batch}")
        out.append(sorted(chosen, key=lambda record: sha256_hex(record.pair_id)))
    return out


@cache
def load() -> tuple[str, list[list[Record]]]:
    """The checked file's SHA-256 and every batch. Downloads once per plugin process."""
    data = fetch_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected_sha256():
        raise RuntimeError(f"the gold standard file changed: SHA-256 {digest}, pinned {expected_sha256()}")
    return digest, cut(parse(data), BATCHES)


def batch(number: int) -> tuple[str, list[Record]]:
    if not 0 <= number < BATCHES:
        raise ValueError(f"batch must be from 0 to {BATCHES - 1}, not {number}")
    digest, batches = load()
    return digest, batches[number]


def words(title: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", title.lower()))


def title_overlap(left: str, right: str) -> float:
    """Jaccard similarity of the two titles' word sets, rounded to 2 decimals."""
    a, b = words(left), words(right)
    if not a and not b:
        return 0.0
    return round(len(a & b) / len(a | b), 2)
