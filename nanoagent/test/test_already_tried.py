"""The already-tried memory hook: what it records, what it blocks, and how its Bloom filter errs."""

from __future__ import annotations

import json
import math

import pytest

from nanoagent.core.hooks import HookContext
from nanoagent.extensions import get_hooks
from nanoagent.hooks.already_tried import PREFIX, AlreadyTried, BloomFilter, simhash


def page(url: str, title: str, noise: str = "", actions=("Next", "Back")) -> str:
    lines = [f"ad {noise}", f"updated {noise}", "alpha beta gamma delta epsilon zeta eta theta iota kappa",
             "lambda mu nu xi omicron pi rho sigma tau upsilon", f"session {noise}"]
    return json.dumps({"status": "ok", "message": "", "page": {"url": url, "title": title, "lines": lines, "actions": list(actions)}})


class Run:
    """One run's triggers, fired the way NanoAgent's loop fires them."""

    def __init__(self, hook) -> None:
        self.hook, self.state = hook, {}

    def ctx(self, trigger, **fields):
        return HookContext(trigger=trigger, messages=[], step=0, state=self.state, **fields)

    def start(self, output: str) -> None:
        self.hook.session_start(self.ctx("session_start"))
        self.hook.after_tool(self.ctx("after_tool", tool_name="start", tool_input={"seed": 1}, tool_output=output))

    def act(self, url: str, action: str, output: str) -> str | None:
        args = {"seed": 1, "url": url, "action": action}
        refusal = self.hook.before_tool(self.ctx("before_tool", tool_name="act", tool_input=args))
        shown = refusal if refusal is not None else output
        self.hook.after_tool(self.ctx("after_tool", tool_name="act", tool_input=args, tool_output=shown, is_error=refusal is not None))
        return refusal

    @property
    def counts(self):
        return self.state["already_tried"]


@pytest.mark.parametrize("memory", ["bloom", "exact"])
def test_a_repeated_action_is_blocked_once_then_allowed(memory):
    run = Run(AlreadyTried(memory=memory))
    run.start(page("https://a/s/1", "Home", "x1"))
    assert run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y1", ("Pay",))) is None
    refusal = run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y1", ("Pay",)))
    assert refusal is not None and refusal.startswith(PREFIX) and "'Next'" in refusal and "'Home'" in refusal
    assert run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y1", ("Pay",))) is None  # insisted
    assert run.counts["blocked"] == 1 and run.counts["overrides"] == 1


def test_the_same_page_under_another_url_and_noise_is_the_same_state():
    run = Run(AlreadyTried(memory="exact"))
    run.start(page("https://a/s/1", "Home", "x1"))
    run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y1", ("Back",)))
    run.act("https://a/s/2", "Back", page("https://a/s/9", "Home", "z9"))  # Home again: new url, new noise
    assert run.act("https://a/s/9", "Next", page("https://a/s/2", "Cart", "y1", ("Back",))) is not None


def test_raw_keys_miss_a_revisit_with_new_noise():
    run = Run(AlreadyTried(memory="exact", key="raw"))
    run.start(page("https://a/s/1", "Home", "x1"))
    run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y1", ("Back",)))
    run.act("https://a/s/2", "Back", page("https://a/s/9", "Home", "z9"))
    assert run.act("https://a/s/9", "Next", page("https://a/s/2", "Cart", "y1", ("Back",))) is None


def test_different_actions_and_pages_are_not_blocked():
    run = Run(AlreadyTried(memory="exact"))
    run.start(page("https://a/s/1", "Home", "x1"))
    run.act("https://a/s/1", "Next", page("https://a/s/2", "Other page entirely", "y", ("Next",)))
    assert run.act("https://a/s/1", "Back", page("https://a/s/3", "Third", "z")) is None
    assert run.counts["blocked"] == 0


def test_failed_actions_are_recorded_and_blocked():
    run = Run(AlreadyTried(memory="bloom"))
    run.start(page("https://a/s/1", "Checkout", "x"))
    error = json.dumps({"status": "error", "message": "503", "page": json.loads(page("https://a/s/1", "Checkout", "x"))["page"]})
    assert run.act("https://a/s/1", "Place order", error) is None
    assert run.act("https://a/s/1", "Place order", error) is not None


def test_unknown_urls_and_other_tools_pass_through():
    run = Run(AlreadyTried())
    run.start(page("https://a/s/1", "Home"))
    assert run.act("https://a/s/404", "Next", "not json") is None
    assert run.hook.before_tool(run.ctx("before_tool", tool_name="submit", tool_input={"answer": "X"})) is None
    assert run.counts["skipped_unknown_url"] == 1


def test_a_refusal_is_not_recorded_as_an_action():
    run = Run(AlreadyTried(memory="exact"))
    run.start(page("https://a/s/1", "Home"))
    run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y", ("Pay",)))
    run.act("https://a/s/1", "Next", "")  # blocked
    assert run.counts["recorded"] == 1


def test_runs_do_not_share_memory():
    hook = AlreadyTried(memory="exact")
    first, second = Run(hook), Run(hook)
    for run in (first, second):
        run.start(page("https://a/s/1", "Home"))
    first.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y", ("Pay",)))
    assert second.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y", ("Pay",))) is None


def test_bloom_filter_never_misses_and_errs_near_theory():
    bloom = BloomFilter(bits=256, hashes=3)
    added = [f"s{i}|a{i}" for i in range(40)]
    for key in added:
        bloom.add(key)
    assert all(key in bloom for key in added)
    probes = [f"t{i}|b{i}" for i in range(20000)]
    rate = sum(key in bloom for key in probes) / len(probes)
    theory = (1 - math.exp(-3 * 40 / 256)) ** 3
    assert abs(rate - theory) < 0.03, (rate, theory)


def failed(url: str, title: str, noise: str = "", actions=("Next", "Back")) -> str:
    shown = json.loads(page(url, title, noise, actions))
    return json.dumps({**shown, "status": "error", "message": "500 Internal Server Error"})


def test_a_persisted_filter_skips_what_failed_before_but_not_what_worked(tmp_path):
    path = tmp_path / "memory.bloom"
    first = Run(AlreadyTried(memory="bloom", persist=str(path)))
    first.start(page("https://a/s/1", "Home", "x1", ("Next", "Pay now")))
    first.act("https://a/s/1", "Pay now", failed("https://a/s/1", "Home", "x1", ("Next", "Pay now")))
    first.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y1", ("Pay",)))
    # The retry starts on another URL with other noise: the same page, matched by its fingerprint.
    second = Run(AlreadyTried(memory="bloom", persist=str(path)))
    second.start(page("https://a/s/9", "Home", "x2", ("Next", "Pay now")))
    refusal = second.act("https://a/s/9", "Pay now", failed("https://a/s/9", "Home", "x2", ("Next", "Pay now")))
    assert refusal is not None and "earlier attempt" in refusal
    assert second.act("https://a/s/9", "Next", page("https://a/s/8", "Cart", "y2", ("Pay",))) is None


def test_a_persisted_filter_needs_the_same_size(tmp_path):
    path = tmp_path / "memory.bloom"
    first = Run(AlreadyTried(memory="bloom", persist=str(path)))
    first.start(page("https://a/s/1", "Home"))
    first.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y", ("Pay",)))
    with pytest.raises(ValueError, match="other bits or hashes"):
        Run(AlreadyTried(memory="bloom", bits=512, persist=str(path))).start(page("https://a/s/1", "Home"))


def test_simhash_is_stable_and_near_for_near_texts():
    base = "one two three four five six seven eight nine ten eleven twelve"
    assert simhash(base) == simhash(base)
    assert bin(simhash(base) ^ simhash(base + " thirteen")).count("1") < bin(simhash(base) ^ simhash("x y z")).count("1")


@pytest.mark.parametrize("name", ["already_tried_bloom.yaml", "already_tried_bloom_small.yaml", "already_tried_exact.yaml", "already_tried_raw.yaml", "already_tried_bloom_block.yaml"])
def test_packaged_yamls_load(name):
    hooks = get_hooks([f"hooks/{name}"])
    assert hooks is not None


def test_bad_settings_are_refused():
    with pytest.raises(ValueError):
        AlreadyTried(memory="lru")
    with pytest.raises(ValueError):
        AlreadyTried(memory="exact", persist="x.json")


def note(run):
    return run.hook.before_llm(run.ctx("before_llm"))


def test_a_page_with_nothing_tried_adds_no_note():
    run = Run(AlreadyTried())
    run.start(page("https://a/s/1", "Home"))
    assert note(run) is None
    assert run.counts["notes"] == 0


def test_a_failed_action_is_named_before_the_agent_can_repeat_it():
    run = Run(AlreadyTried())
    run.start(page("https://a/s/1", "Checkout", "x", ("Place order", "Confirm on the secure page")))
    assert note(run) is None
    failed = json.dumps({"status": "error", "message": "503", "page": json.loads(page("https://a/s/1", "Checkout", "x", ("Place order", "Confirm on the secure page")))["page"]})
    run.act("https://a/s/1", "Place order", failed)
    text = note(run)
    assert text is not None and "'Place order' (failed)" in text and "Confirm" not in text
    assert note(run) is None  # said once per arrival, not every turn


def test_a_revisit_under_new_noise_names_what_was_taken_there():
    run = Run(AlreadyTried(memory="exact"))
    run.start(page("https://a/s/1", "Home", "x1"))
    run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y1", ("Back",)))
    note(run)
    run.act("https://a/s/2", "Back", page("https://a/s/9", "Home", "z9"))
    text = note(run)
    assert text is not None and "'Next'" in text and "(failed)" not in text


def test_annotate_and_block_can_be_turned_off():
    run = Run(AlreadyTried(annotate=False, block=False))
    run.start(page("https://a/s/1", "Home"))
    run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y", ("Pay",)))
    assert run.act("https://a/s/1", "Next", page("https://a/s/2", "Cart", "y", ("Pay",))) is None
    run.act("https://a/s/2", "Pay", page("https://a/s/1", "Home"))
    assert note(run) is None
