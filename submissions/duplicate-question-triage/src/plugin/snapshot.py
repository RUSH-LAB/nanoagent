"""The bundled Stack Exchange snapshot: read, checked against its pinned hash, and cut into batches.

The snapshot (snapshot.json.gz, next to this file) is derived from the stats.stackexchange.com data
dump of 2024-04-06 on archive.org (stats.stackexchange.com.7z, SHA-256
09e73827b20d9161ee3ff3d898dffe0cd9f12c9b79ceaa5d5fea50480ba5c2de). Stack Exchange content is licensed
CC BY-SA; every post in the snapshot keeps its own license version, its author, a link to the
author's profile and its address https://stats.stackexchange.com/q/<id>. Titles are kept in full;
bodies are excerpted (HTML removed, links to other questions replaced by [link], the first 400
characters).

Ground truth is the site's own duplicate links (PostLinks, LinkTypeId 3): a new question was closed
as a duplicate of an older one, its original. Each batch holds 6 new questions; each new question
has 5 candidate questions in the order of the SHA-256 of their post ids. For 4 of the 6 the original
is one of the candidates; for the other 2 it is left out and the right answer is none. No candidate
slot is the right answer for more than 2 questions of a batch, so the best constant answer (none, or
any one slot) is right for exactly 2 of 6. The negatives were picked once, when the snapshot was
built, by MinHash and banded LSH over the site's 213,761 questions; the file pins that choice.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from functools import cache
from pathlib import Path

SNAPSHOT_FILE = Path(__file__).with_name("snapshot.json.gz")
SNAPSHOT_SHA256 = "810a82bef56a4712ee8157f9a2059b2afce37a798b2f4cd376939e511556f9f9"
BATCHES = 150
QUESTIONS_PER_BATCH = 6
CANDIDATES = 5
NONE_PER_BATCH = 2
MAX_SAME_SLOT = 2
EXCERPT_CHARS = 400
STOPWORD_TEXT = (
    "a about above after again all also am an and any are as at be been being below between both but by "
    "can could did do does doing down during each few for from further had has have having he her here hers "
    "him his how i if in into is it its itself just me more most my no nor not now of off on once only or other "
    "our out over own same she should so some such than that the their them then there these they this those "
    "through to too under until up very was we were what when where which while who whom why will with would "
    "you your"
)
STOPWORDS = frozenset(STOPWORD_TEXT.split())


@dataclass(frozen=True)
class Post:
    post_id: int
    title: str
    excerpt: str


@dataclass(frozen=True)
class Case:
    question: Post
    original_id: int
    candidates: tuple[Post, ...]

    @property
    def answer(self) -> str:
        """c1 to c5, the slot of the original among the candidates, or none when it is left out."""
        ids = [post.post_id for post in self.candidates]
        return f"c{ids.index(self.original_id) + 1}" if self.original_id in ids else "none"


def read_bytes() -> bytes:
    return SNAPSHOT_FILE.read_bytes()


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def by_hash(post_ids: list[int]) -> list[int]:
    return sorted(post_ids, key=lambda post_id: sha256_hex(str(post_id)))


def _post(posts: dict, post_id: int) -> Post:
    entry = posts.get(str(post_id))
    if entry is None:
        raise ValueError(f"the snapshot has no post {post_id}")
    if not entry["title"].strip() or not entry["excerpt"].strip():
        raise ValueError(f"post {post_id} has an empty title or excerpt")
    if len(entry["excerpt"]) > EXCERPT_CHARS:
        raise ValueError(f"post {post_id} shows more than {EXCERPT_CHARS} characters")
    return Post(post_id, entry["title"], entry["excerpt"])


def _case(posts: dict, entry: dict) -> Case:
    candidates = [int(post_id) for post_id in entry["candidates"]]
    question = int(entry["question"])
    if len(candidates) != CANDIDATES or len(set(candidates)) != CANDIDATES or question in candidates:
        raise ValueError(f"question {question} needs {CANDIDATES} distinct candidates other than itself")
    if candidates != by_hash(candidates):
        raise ValueError(f"question {question}'s candidates are not in the order of their SHA-256")
    return Case(_post(posts, question), int(entry["original"]), tuple(_post(posts, post_id) for post_id in candidates))


def check_batch(number: int, cases: list[Case]) -> None:
    """Raise unless the batch has the fixed shape: 6 distinct questions in SHA-256 order, 2 nones, no slot over 2."""
    questions = [case.question.post_id for case in cases]
    if len(cases) != QUESTIONS_PER_BATCH or len(set(questions)) != QUESTIONS_PER_BATCH:
        raise ValueError(f"batch {number} must hold {QUESTIONS_PER_BATCH} distinct questions")
    if questions != by_hash(questions):
        raise ValueError(f"batch {number}'s questions are not in the order of their SHA-256")
    counts = Counter(case.answer for case in cases)
    if counts["none"] != NONE_PER_BATCH or any(n > MAX_SAME_SLOT for a, n in counts.items() if a != "none"):
        raise ValueError(f"batch {number} breaks the fixed composition: {dict(sorted(counts.items()))}")


def parse(data: bytes) -> tuple[str, list[list[Case]]]:
    """The snapshot's site and every batch, each checked for the fixed shape."""
    snapshot = json.loads(gzip.decompress(data).decode("utf-8"))
    posts = snapshot["posts"]
    batches = [[_case(posts, entry) for entry in batch] for batch in snapshot["batches"]]
    for number, cases in enumerate(batches):
        check_batch(number, cases)
    return snapshot["site"], batches


@cache
def load() -> tuple[str, str, list[list[Case]]]:
    """The checked file's SHA-256, its site and every batch. Reads once per plugin process."""
    data = read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SNAPSHOT_SHA256:
        raise RuntimeError(f"the bundled snapshot changed: SHA-256 {digest}, pinned {SNAPSHOT_SHA256}")
    site, batches = parse(data)
    if len(batches) != BATCHES:
        raise ValueError(f"the snapshot holds {len(batches)} batches, not {BATCHES}")
    return digest, site, batches


def batch(number: int) -> tuple[str, str, list[Case]]:
    if not 0 <= number < BATCHES:
        raise ValueError(f"batch must be from 0 to {BATCHES - 1}, not {number}")
    digest, site, batches = load()
    return digest, site, batches[number]


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOPWORDS


def word_overlap(left: str, right: str) -> float:
    """Jaccard similarity of the two texts' non-stopword word sets, rounded to 2 decimals."""
    a, b = words(left), words(right)
    if not a and not b:
        return 0.0
    return round(len(a & b) / len(a | b), 2)


def shown_text(post: Post) -> str:
    """What the hint compares: the title and the excerpt."""
    return post.title + " " + post.excerpt
