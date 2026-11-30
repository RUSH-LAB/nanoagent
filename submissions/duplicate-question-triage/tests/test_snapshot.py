"""The real bundled snapshot: its pinned hash, its 150 fixed batches, its attribution, and nothing that leaks."""

from __future__ import annotations

import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from contract import BatchInput, Choice
from plugin import snapshot
from plugin.triage import pin_answers, read_batch

pytestmark = pytest.mark.bundled

SITE = "stats.stackexchange.com"


def raw() -> dict:
    return json.loads(gzip.decompress(snapshot.SNAPSHOT_FILE.read_bytes()))


def test_the_bundled_file_matches_its_pinned_hash_and_is_small() -> None:
    data = snapshot.SNAPSHOT_FILE.read_bytes()
    assert hashlib.sha256(data).hexdigest() == snapshot.SNAPSHOT_SHA256
    assert len(data) < 2 * 1024 * 1024
    digest, site, batches = snapshot.load()
    assert digest == snapshot.SNAPSHOT_SHA256 and site == SITE and len(batches) == snapshot.BATCHES == 150


def test_every_batch_has_the_fixed_composition_and_no_question_repeats(tmp_path: Path) -> None:
    answers = Counter()
    questions = []
    for batch in range(snapshot.BATCHES):
        keys = pin_answers(BatchInput(batch=batch), tmp_path).keys
        counts = Counter(entry.answer for entry in keys)
        assert counts[Choice.NONE] == 2 and max(n for c, n in counts.items() if c is not Choice.NONE) <= 2
        answers.update(counts)
        questions += [entry.question_id for entry in keys]
    assert len(questions) == len(set(questions)) == 900
    assert answers[Choice.NONE] == 300
    assert all(100 <= answers[Choice(f"c{i}")] <= 140 for i in range(1, 6))  # the original's slot is spread out


def test_the_source_and_attribution_are_recorded() -> None:
    value = raw()
    source = value["source"]
    assert value["site"] == SITE
    assert source["file"] == "stats.stackexchange.com.7z" and source["dump_date"] == "2024-04-06"
    assert source["sha256"] == "09e73827b20d9161ee3ff3d898dffe0cd9f12c9b79ceaa5d5fea50480ba5c2de"
    assert "CC BY-SA" in source["license"] and "excerpted" in source["attribution"]
    for post_id, post in value["posts"].items():
        assert post["url"] == f"https://{SITE}/q/{post_id}"
        assert post["license"].startswith("CC BY-SA ")
        assert post["author"]
        assert post["author_url"] is None or re.fullmatch(rf"https://{re.escape(SITE)}/users/\d+", post["author_url"])


def test_no_shown_text_links_to_a_question_or_names_a_post_id(tmp_path: Path) -> None:
    for batch in range(snapshot.BATCHES):
        shown = read_batch(BatchInput(batch=batch), tmp_path)
        texts = [q.title + " " + q.excerpt for q in shown.questions]
        texts += [c.title + " " + c.excerpt for q in shown.questions for c in q.candidates]
        assert not any(re.search(r"(?:/questions/|/q/)\d+", t) for t in texts), batch
        for entry in pin_answers(BatchInput(batch=batch), tmp_path).keys:
            # Ids of 4 digits or more; a smaller one is just a number a question may contain.
            for post_id in [entry.question_id, entry.original_id, *entry.candidate_ids]:
                assert post_id < 1000 or not any(re.search(rf"(?<!\d){post_id}(?!\d)", t) for t in texts), (
                    batch,
                    post_id,
                )


def test_the_decide_state_stays_within_the_token_budget(tmp_path: Path) -> None:
    # The decider sees the read_batch output in two requests; keep it well under 65,536 tokens in all.
    from slimconfig import plain_output

    longest = max(
        len(json.dumps(plain_output(read_batch(BatchInput(batch=b), tmp_path)), indent=2))
        for b in range(snapshot.BATCHES)
    )
    assert longest < 40_000  # characters, about 10,000 tokens
