"""Offline fixtures: a small snapshot in the bundled file's own format, made up here, so most tests do not
depend on the real data. Tests marked ``bundled`` read the real bundled snapshot instead."""

from __future__ import annotations

import gzip
import hashlib
import json

import pytest

from plugin import snapshot
from verifier import rules

FIXTURE_BATCHES = 4
# Each batch's answers, q1 to q6 before rotation: 2 nones and no slot more than twice.
PATTERN = ["c1", "none", "c2", "c3", "none", "c4"]


def by_hash(ids: list[int]) -> list[int]:
    return sorted(ids, key=lambda post_id: hashlib.sha256(str(post_id).encode("utf-8")).hexdigest())


def fixture_snapshot(batches: int = FIXTURE_BATCHES) -> dict:
    posts, out = {}, []

    def post(post_id: int, title: str, body: str) -> None:
        posts[str(post_id)] = {
            "title": title,
            "excerpt": body,
            "url": f"https://stats.example.org/q/{post_id}",
            "author": f"user{post_id}",
            "author_url": f"https://stats.example.org/users/{post_id}",
            "license": "CC BY-SA 4.0",
        }

    for b in range(batches):
        answers = PATTERN[b % 6 :] + PATTERN[: b % 6]
        questions = by_hash([10_000 + 100 * b + i for i in range(6)])
        entries = []
        for position, (question, answer) in enumerate(zip(questions, answers)):
            body = "I fit a regression model and the residuals look odd. " * (8 if position == 0 else 2)
            post(
                question,
                f"Why are my residuals skewed in case {b}.{position}?",
                body[:399].rstrip() + "…" if len(body) > 400 else body,
            )
            candidates = by_hash([500_000 + 1_000 * b + 10 * position + j for j in range(5)])
            for j, candidate in enumerate(candidates):
                post(candidate, f"How do I estimate a variance, variant {j}?", "I have a sample and want its variance.")
            original = candidates[int(answer[1:]) - 1] if answer != "none" else 900_000 + 10 * b + position
            entries.append({"question": question, "original": original, "candidates": candidates})
        out.append(entries)
    return {
        "format": "duplicate-question-triage/snapshot/1",
        "site": "stats.example.org",
        "source": {},
        "build": {},
        "posts": posts,
        "batches": out,
    }


def gzipped(value: dict) -> bytes:
    return gzip.compress(json.dumps(value, sort_keys=True).encode("utf-8"), mtime=0)


FIXTURE = gzipped(fixture_snapshot())
FIXTURE_SHA256 = hashlib.sha256(FIXTURE).hexdigest()


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest):
    """Every test reads the fixture, unless it is marked bundled."""
    snapshot.load.cache_clear()
    if request.node.get_closest_marker("bundled"):
        yield
        snapshot.load.cache_clear()
        return
    monkeypatch.setattr(snapshot, "read_bytes", lambda: FIXTURE)
    monkeypatch.setattr(snapshot, "SNAPSHOT_SHA256", FIXTURE_SHA256)
    monkeypatch.setattr(snapshot, "BATCHES", FIXTURE_BATCHES)
    monkeypatch.setattr(rules, "SNAPSHOT_SHA256", FIXTURE_SHA256)
    monkeypatch.setattr(rules, "BATCHES", FIXTURE_BATCHES)
    yield
    snapshot.load.cache_clear()
